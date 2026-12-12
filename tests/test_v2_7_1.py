"""Version 2.7.1: several adhans picked at random, one per prayer, call at the iqamah."""

from __future__ import annotations

import itertools
from datetime import datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    async_capture_events,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.muslim_calendar import adhan
from custom_components.muslim_calendar.const import DOMAIN, EVENT_PRAYER

from .test_v2_5 import LOCATION, _entry, _setup, _state, _sub

SPEAKER = "media_player.living_room"


def _media(name: str) -> dict[str, str]:
    return {
        "media_content_id": f"media-source://media_source/local/{name}.mp3",
        "media_content_type": "audio/mpeg",
    }


SETTINGS = {
    **LOCATION,
    "adhan_players": [SPEAKER],
    "adhan_media": [_media("makkah"), _media("madinah"), _media("aqsa")],
    "adhan_media_maghrib": [_media("maghrib")],
    "iqamah_media": [_media("iqamah")],
    "adhan_volume": 0,
}


def _played(calls) -> list[str]:
    return [c.data["media_content_id"].rsplit("/", 1)[1] for c in calls]


@pytest.fixture
def speaker(hass: HomeAssistant):
    hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})
    return async_mock_service(hass, "media_player", "play_media")


def test_media_list() -> None:
    """2.7.0 stored one media, 2.7.1 a list."""
    assert adhan.media_list(None) == []
    assert adhan.media_list(_media("a")) == [_media("a")]
    assert adhan.media_list([_media("a"), {"media_content_id": ""}]) == [_media("a")]
    assert adhan.media_list([{"media_content_id": "x"}]) == [
        {"media_content_id": "x", "media_content_type": "music"}
    ]


async def test_random_and_per_prayer(
    hass: HomeAssistant, time_zone, speaker, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The default adhans are picked at random; Maghrib has its own, and
    Fajr, without one, takes the default ones."""
    entry = _entry(hass, ("Home", SETTINGS))
    await _setup(hass, entry)
    player = entry.runtime_data[_sub(entry, "Home")].adhan
    picks = itertools.cycle([2, 0, 1])
    monkeypatch.setattr(adhan.random, "choice", lambda seq: seq[next(picks) % len(seq)])
    for prayer in ("asr", "fajr", "isha"):
        await player.async_play(prayer)
    assert _played(speaker) == ["aqsa.mp3", "makkah.mp3", "madinah.mp3"]
    await player.async_play("maghrib")
    assert _played(speaker)[-1] == "maghrib.mp3"
    assert player.choices("jumua") == SETTINGS["adhan_media"]


async def test_random_choice_varies(hass: HomeAssistant, time_zone, speaker) -> None:
    entry = _entry(hass, ("Home", SETTINGS))
    await _setup(hass, entry)
    player = entry.runtime_data[_sub(entry, "Home")].adhan
    for _ in range(40):
        await player.async_play("dhuhr")
    assert set(_played(speaker)) == {"makkah.mp3", "madinah.mp3", "aqsa.mp3"}


async def test_iqamah_call(
    hass: HomeAssistant, time_zone, speaker, freezer: FrozenDateTimeFactory
) -> None:
    """Dhuhr in Angers on 1 December 2026 at 12:52, iqamah at 13:02: the call
    plays at the iqamah while its switch is on, and the event tells it."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 53, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", SETTINGS))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    switch = _state(hass, "switch", f"{home}_iqamah_call_dhuhr")
    assert switch.state == "on"
    events = async_capture_events(hass, EVENT_PRAYER)

    freezer.move_to(datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert _played(speaker) == ["iqamah.mp3"]
    assert events[-1].data["kind"] == "iqamah"
    assert events[-1].data["iqamah_enabled"] is True
    iqamah = _state(hass, "event", f"{home}_iqamah_event")
    assert iqamah.attributes["iqamah_enabled"] is True

    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": switch.entity_id}, blocking=True
    )
    coordinator = entry.runtime_data[home]
    freezer.move_to(coordinator.data["iqamah_times"]["asr"])
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    # The adhan of Asr, then its iqamah: Dhuhr's switch only mutes Dhuhr.
    played = _played(speaker)
    assert played[-1] == "iqamah.mp3"
    assert played.count("iqamah.mp3") == 2
    assert coordinator.iqamah_enabled["dhuhr"] is False


async def test_no_iqamah_call_by_default(
    hass: HomeAssistant, time_zone, speaker, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 13, 1, 0, tzinfo=tz))
    settings = {k: v for k, v in SETTINGS.items() if k != "iqamah_media"}
    await _setup(hass, _entry(hass, ("Home", settings)))
    freezer.move_to(datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert speaker == []


async def test_play_iqamah_action(hass: HomeAssistant, time_zone, speaker) -> None:
    from homeassistant.exceptions import ServiceValidationError

    settings = {k: v for k, v in SETTINGS.items() if k != "iqamah_media"}
    entry = _entry(hass, ("Home", SETTINGS), ("Trip", {**settings, "adhan_players": [SPEAKER]}))
    await _setup(hass, entry)
    await hass.services.async_call(
        DOMAIN, "play_adhan", {"prayer": "isha", "kind": "iqamah"}, blocking=True
    )
    await hass.async_block_till_done(wait_background_tasks=True)
    assert _played(speaker) == ["iqamah.mp3"]
    trip = entry.runtime_data[_sub(entry, "Trip")].device_id
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "play_adhan", {"device_id": trip, "kind": "iqamah"}, blocking=True
        )


# ------------------------------------------------- announcements (Google Home)


async def test_announce_buttons(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """The buttons speak the answers of Assist on the players of the
    location, in the language of Home Assistant."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 13, 0, 0, tzinfo=tz))
    hass.config.language = "fr"
    hass.states.async_set("tts.google_translate_fr", "unknown")
    speak = async_mock_service(hass, "tts", "speak")
    entry = _entry(hass, ("Home", SETTINGS))
    await _setup(hass, entry)
    home = _sub(entry, "Home")

    for key in ("announce_next_prayer", "announce_day_times", "announce_hijri_date"):
        button = _state(hass, "button", f"{home}_{key}")
        await hass.services.async_call(
            "button", "press", {"entity_id": button.entity_id}, blocking=True
        )
    assert [c.data["entity_id"] for c in speak] == ["tts.google_translate_fr"] * 3
    assert speak[0].data["media_player_entity_id"] == [SPEAKER]
    messages = [c.data["message"] for c in speak]
    assert messages[0].startswith("La prochaine prière est Asr à ")
    assert messages[1].startswith("Aujourd'hui : Fajr ")
    assert "Dhohr 12:52" in messages[1]
    assert messages[2] == "Nous sommes le 21 Joumada al-Akhira 1448 H."


async def test_announce_engine_and_errors(hass: HomeAssistant, time_zone) -> None:
    """The engine of the location wins; without players, the press fails."""
    from homeassistant.exceptions import HomeAssistantError

    hass.states.async_set("tts.first", "unknown")
    speak = async_mock_service(hass, "tts", "speak")
    no_players = {k: v for k, v in SETTINGS.items() if k != "adhan_players"}
    entry = _entry(
        hass,
        ("Home", {**SETTINGS, "announce_tts": "tts.chosen"}),
        ("Trip", no_players),
    )
    await _setup(hass, entry)
    home = _state(hass, "button", f"{_sub(entry, 'Home')}_announce_hijri_date")
    await hass.services.async_call("button", "press", {"entity_id": home.entity_id}, blocking=True)
    assert speak[0].data["entity_id"] == "tts.chosen"
    trip = _state(hass, "button", f"{_sub(entry, 'Trip')}_announce_hijri_date")
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "button", "press", {"entity_id": trip.entity_id}, blocking=True
        )
