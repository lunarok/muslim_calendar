"""Adhan player of Muslim Calendar (2.7).

Each location may have media players, a media for the adhan of Fajr and
one for the other prayers, and a volume (section "Adhan" of its form). At
the adhan of a prayer whose switch is on, the adhan plays on every player:

- the volume is set (when one is chosen), then set back when the adhan
  ends, or after ``ADHAN_MAX_SECONDS``;
- a player that supports announcements (Sonos, Music Assistant, ESPHome,
  Cast...) plays the adhan as an announcement: it pauses what it plays and
  resumes it afterwards by itself;
- any other player that is playing is paused first. Home Assistant gives
  no generic way to resume what it played: it stays paused.

The action ``muslim_calendar.play_adhan`` plays it at once, for a test.
"""

from __future__ import annotations

import asyncio
import logging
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
    STATE_PLAYING,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    ADHAN_MAX_SECONDS,
    CONF_ADHAN_MEDIA,
    CONF_ADHAN_MEDIA_FAJR,
    CONF_ADHAN_PLAYERS,
    CONF_ADHAN_VOLUME,
    DEFAULT_ADHAN_VOLUME,
    DOMAIN,
    KIND_ADHAN,
)

_LOGGER = logging.getLogger(__name__)

MEDIA_PLAYER = "media_player"


class AdhanPlayer:
    """Plays the adhan of one location."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any], location: str) -> None:
        """Initialize from the settings of the location."""
        self.hass = hass
        self.location = location
        self.players: list[str] = list(config.get(CONF_ADHAN_PLAYERS) or [])
        self.media: dict[str, str] | None = config.get(CONF_ADHAN_MEDIA)
        self.media_fajr: dict[str, str] | None = config.get(CONF_ADHAN_MEDIA_FAJR)
        self.volume = int(config.get(CONF_ADHAN_VOLUME, DEFAULT_ADHAN_VOLUME))

    @property
    def configured(self) -> bool:
        """Whether there is something to play, and where."""
        return bool(self.players and (self.media or self.media_fajr))

    def media_for(self, prayer: str) -> dict[str, str] | None:
        """The media of a prayer: Fajr has its own when one is chosen."""
        if prayer == "fajr" and self.media_fajr:
            return self.media_fajr
        return self.media or self.media_fajr

    @callback
    def on_prayer(self, prayer: str, kind: str, at: datetime, enabled: bool) -> None:
        """At an adhan whose switch is on, play it in the background."""
        if kind != KIND_ADHAN or not enabled or not self.configured:
            return
        self.hass.async_create_background_task(
            self.async_play(prayer), f"{DOMAIN} adhan {self.location} {prayer}"
        )

    async def async_play(self, prayer: str, players: list[str] | None = None) -> None:
        """Play the adhan of a prayer on every player, at the same time."""
        media = self.media_for(prayer)
        if media is None:
            return
        _LOGGER.debug("Adhan of %s in %s", prayer, self.location)
        await asyncio.gather(
            *(self._play_on(player, media) for player in players or self.players)
        )

    async def _play_on(self, player: str, media: dict[str, str]) -> None:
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
                ATTR_MEDIA_CONTENT_TYPE: media.get("media_content_type") or "music",
            }
            if announce:
                data[ATTR_MEDIA_ANNOUNCE] = True
            await self._call("play_media", data)
            if restore is not None:
                await self._wait_end(player, media["media_content_id"])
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
