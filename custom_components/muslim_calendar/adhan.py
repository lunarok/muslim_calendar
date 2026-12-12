"""Adhan player of Muslim Calendar (2.7).

Each location may have media players, adhans (several, one is picked at
random each time), adhans of its own for any prayer, a call for the
iqamah and a volume (section "Adhan" of its form). At the adhan (or the
iqamah) of a prayer whose switch is on, it plays on every player:

- the volume is set (when one is chosen), then set back when the adhan
  ends, or after ``ADHAN_MAX_SECONDS``;
- a player that supports announcements (Sonos, Music Assistant, ESPHome,
  Cast...) plays the adhan as an announcement: it pauses what it plays and
  resumes it afterwards by itself;
- any other player that is playing is paused first. Home Assistant gives
  no generic way to resume what it played: it stays paused.

Since 3.0, other players (a TV...) may be paused during the adhan when they
are playing, and played again when it ends (``adhan_resume``).

The action ``muslim_calendar.play_adhan`` plays it at once, for a test.
"""

from __future__ import annotations

import asyncio
import logging
import random
from datetime import datetime
from typing import Any

from homeassistant.components.media_player import (
    ATTR_MEDIA_ANNOUNCE,
    ATTR_MEDIA_CONTENT_ID,
    ATTR_MEDIA_CONTENT_TYPE,
    ATTR_MEDIA_VOLUME_LEVEL,
    MediaPlayerEntityFeature,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_SUPPORTED_FEATURES,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    ADHAN_MAX_SECONDS,
    ADHAN_PRAYERS,
    CONF_ADHAN_MEDIA,
    CONF_ADHAN_PAUSE_PLAYERS,
    CONF_ADHAN_PLAYERS,
    CONF_ADHAN_RESUME,
    CONF_ADHAN_VOLUME,
    CONF_IQAMAH_MEDIA,
    DEFAULT_ADHAN_RESUME,
    DEFAULT_ADHAN_VOLUME,
    DOMAIN,
    KIND_ADHAN,
    KIND_IQAMAH,
    adhan_media_key,
)

_LOGGER = logging.getLogger(__name__)

MEDIA_PLAYER = "media_player"

type Media = dict[str, str]


def media_list(value: Any) -> list[Media]:
    """The media of a setting: a list, or a single one (2.7.0)."""
    if not value:
        return []
    items = value if isinstance(value, list) else [value]
    return [
        {
            "media_content_id": item["media_content_id"],
            "media_content_type": item.get("media_content_type") or "music",
        }
        for item in items
        if isinstance(item, dict) and item.get("media_content_id")
    ]


class AdhanPlayer:
    """Plays the adhan of one location."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any], location: str) -> None:
        """Initialize from the settings of the location."""
        self.hass = hass
        self.location = location
        self.players: list[str] = list(config.get(CONF_ADHAN_PLAYERS) or [])
        self.media = media_list(config.get(CONF_ADHAN_MEDIA))
        self.prayer_media = {
            prayer: media_list(config.get(adhan_media_key(prayer)))
            for prayer in ADHAN_PRAYERS
        }
        self.iqamah_media = media_list(config.get(CONF_IQAMAH_MEDIA))
        self.volume = int(config.get(CONF_ADHAN_VOLUME, DEFAULT_ADHAN_VOLUME))
        # Other players paused during the adhan (3.0).
        self.pause_players: list[str] = [
            player
            for player in config.get(CONF_ADHAN_PAUSE_PLAYERS) or []
            if player not in self.players
        ]
        self.resume = bool(config.get(CONF_ADHAN_RESUME, DEFAULT_ADHAN_RESUME))

    @property
    def configured(self) -> bool:
        """Whether there is an adhan to play, and where."""
        return bool(
            self.players and (self.media or any(self.prayer_media.values()))
        )

    def choices(self, prayer: str, kind: str = KIND_ADHAN) -> list[Media]:
        """The media a call may play: those of the prayer, or the default ones."""
        if kind == KIND_IQAMAH:
            return self.iqamah_media
        return self.prayer_media.get(prayer) or self.media

    @callback
    def on_prayer(self, prayer: str, kind: str, at: datetime, enabled: bool) -> None:
        """At an adhan or iqamah whose switch is on, play it in the background."""
        if not enabled or not self.players or not self.choices(prayer, kind):
            return
        self.hass.async_create_background_task(
            self.async_play(prayer, kind=kind), f"{DOMAIN} {kind} {self.location} {prayer}"
        )

    async def async_play(
        self, prayer: str, players: list[str] | None = None, kind: str = KIND_ADHAN
    ) -> None:
        """Play the call of a prayer on every player, at the same time; the
        media is picked at random among those of the prayer."""
        choices = self.choices(prayer, kind)
        if not choices:
            return
        media = random.choice(choices)
        _LOGGER.debug("%s of %s in %s: %s", kind, prayer, self.location, media)
        paused = await self._pause_others()
        wait = bool(paused) and self.resume
        try:
            await asyncio.gather(
                *(
                    self._play_on(player, media, wait)
                    for player in players or self.players
                )
            )
        finally:
            if wait:
                await self._resume(paused)

    async def _pause_others(self) -> list[str]:
        """Pause the other players that are playing (3.0); return them."""
        paused: list[str] = []
        for player in self.pause_players:
            state = self.hass.states.get(player)
            if state is None or state.state != STATE_PLAYING:
                continue
            features = MediaPlayerEntityFeature(
                state.attributes.get(ATTR_SUPPORTED_FEATURES, 0)
            )
            if MediaPlayerEntityFeature.PAUSE not in features:
                continue
            try:
                await self._call("media_pause", {ATTR_ENTITY_ID: player})
            except HomeAssistantError as err:
                _LOGGER.warning("Adhan: %s could not be paused: %s", player, err)
                continue
            paused.append(player)
        return paused

    async def _resume(self, paused: list[str]) -> None:
        """Play again the players paused for the adhan, unless they were
        changed meanwhile."""
        for player in paused:
            state = self.hass.states.get(player)
            if state is None or state.state != STATE_PAUSED:
                continue
            try:
                await self._call("media_play", {ATTR_ENTITY_ID: player})
            except HomeAssistantError as err:
                _LOGGER.warning("Adhan: %s could not be resumed: %s", player, err)

    async def _play_on(self, player: str, media: Media, wait: bool = False) -> None:
        state = self.hass.states.get(player)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            _LOGGER.warning("Adhan: %s is not available", player)
            return
        features = MediaPlayerEntityFeature(state.attributes.get(ATTR_SUPPORTED_FEATURES, 0))
        announce = MediaPlayerEntityFeature.MEDIA_ANNOUNCE in features
        target = {ATTR_ENTITY_ID: player}
        restore: float | None = None
        try:
            if self.volume and MediaPlayerEntityFeature.VOLUME_SET in features:
                restore = state.attributes.get(ATTR_MEDIA_VOLUME_LEVEL)
                await self._call("volume_set", {**target, ATTR_MEDIA_VOLUME_LEVEL: self.volume / 100})
            if (
                not announce
                and state.state == STATE_PLAYING
                and MediaPlayerEntityFeature.PAUSE in features
            ):
                await self._call("media_pause", target)
            data = {
                **target,
                ATTR_MEDIA_CONTENT_ID: media["media_content_id"],
                ATTR_MEDIA_CONTENT_TYPE: media["media_content_type"],
            }
            if announce:
                data[ATTR_MEDIA_ANNOUNCE] = True
            await self._call("play_media", data)
            if restore is not None or wait:
                await self._wait_end(player, media["media_content_id"])
            if restore is not None:
                await self._call("volume_set", {**target, ATTR_MEDIA_VOLUME_LEVEL: restore})
        except HomeAssistantError as err:
            _LOGGER.warning("Adhan: %s could not play it: %s", player, err)

    async def _call(self, service: str, data: dict[str, Any]) -> None:
        await self.hass.services.async_call(MEDIA_PLAYER, service, data, blocking=True)

    async def _wait_end(self, player: str, media_id: str) -> None:
        """Wait until the player stops playing the adhan, at most
        ``ADHAN_MAX_SECONDS``: some players don't report an announcement."""
        done = asyncio.Event()
        started = False

        @callback
        def _check(state) -> None:
            nonlocal started
            if state is None:
                return
            playing = state.state == STATE_PLAYING and (
                state.attributes.get(ATTR_MEDIA_CONTENT_ID) in (None, media_id)
            )
            if playing:
                started = True
            elif started:
                done.set()

        @callback
        def _changed(event: Event[EventStateChangedData]) -> None:
            _check(event.data["new_state"])

        unsub = async_track_state_change_event(self.hass, player, _changed)
        try:
            _check(self.hass.states.get(player))
            async with asyncio.timeout(ADHAN_MAX_SECONDS):
                await done.wait()
        except TimeoutError:
            _LOGGER.debug("Adhan: no end reported by %s, volume set back", player)
        finally:
            unsub()
