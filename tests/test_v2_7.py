"""Version 2.7: adhan switches and Assist."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components import conversation
from homeassistant.core import Context, HomeAssistant, State
from homeassistant.helpers import intent
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    async_capture_events,
    async_fire_time_changed,
    mock_restore_cache,
)

from custom_components.muslim_calendar import assist
from custom_components.muslim_calendar.const import DOMAIN, EVENT_PRAYER

from .test_v2_5 import LOCATION, SHARED, _entry, _setup, _state, _sub

# ------------------------------------------------------------------ switches


async def test_adhan_switches(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Six switches per location; Jumu'a is off (Dhuhr already fires on
    Fridays). A switch turned off marks its adhan as disabled."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 51, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    states = {
        prayer: _state(hass, "switch", f"{home}_adhan_{prayer}").state
        for prayer in ("fajr", "dhuhr", "asr", "maghrib", "isha", "jumua")
    }
    assert states == {
        "fajr": "on", "dhuhr": "on", "asr": "on", "maghrib": "on", "isha": "on",
        "jumua": "off",
    }

    dhuhr = _state(hass, "switch", f"{home}_adhan_dhuhr").entity_id
    await hass.services.async_call("switch", "turn_off", {"entity_id": dhuhr}, blocking=True)
    assert hass.states.get(dhuhr).state == "off"
    events = async_capture_events(hass, EVENT_PRAYER)
    freezer.move_to(datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [(e.data["prayer"], e.data["adhan_enabled"]) for e in events] == [("dhuhr", False)]
    adhan = _state(hass, "event", f"{home}_adhan_event")
    assert adhan.attributes["event_type"] == "dhuhr"
    assert adhan.attributes["adhan_enabled"] is False

    # The iqamah has no switch.
    freezer.move_to(datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert "adhan_enabled" not in events[-1].data

    # Kept when the entry reloads (options changed).
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(dhuhr).state == "off"


async def test_adhan_switch_restored(hass: HomeAssistant, time_zone) -> None:
    """The switches keep their state when Home Assistant restarts."""
    entry = _entry(hass, ("Home", LOCATION))
    home = _sub(entry, "Home")
    mock_restore_cache(
        hass,
        [
            State("switch.home_adhan_fajr", "off"),
            State("switch.home_adhan_jumua", "on"),
        ],
    )
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    for prayer in ("fajr", "jumua"):
        registry.async_get_or_create(
            "switch",
            DOMAIN,
            f"{home}_adhan_{prayer}",
            suggested_object_id=f"home_adhan_{prayer}",
            config_entry=entry,
            config_subentry_id=home,
        )
    await _setup(hass, entry)
    assert hass.states.get("switch.home_adhan_fajr").state == "off"
    assert hass.states.get("switch.home_adhan_jumua").state == "on"
    coordinator = entry.runtime_data[home]
    assert coordinator.adhan_enabled["fajr"] is False
    assert coordinator.adhan_enabled["jumua"] is True


# -------------------------------------------------------------------- assist


def _location(hass: HomeAssistant, entry, title: str) -> assist.Location:
    coordinator = entry.runtime_data[_sub(entry, title)]
    return assist.Location(title, coordinator.data)


async def test_answers(hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory) -> None:
    """Answers in Angers on Tuesday 1 December 2026 at 13:00 (UOIF):
    Dhuhr 12:52 is past, Asr 15:03 is next."""
    tz = dt_util.get_default_time_zone()
    now = datetime(2026, 12, 1, 13, 0, 0, tzinfo=tz)
    freezer.move_to(now)
    entry = _entry(
        hass, ("Home", {**LOCATION, "jumua_time": "13:30"}), ("Trip", {**LOCATION, "lat": 21.42, "lon": 39.83})
    )
    await _setup(hass, entry)
    home = _location(hass, entry, "Home")
    data = home.data
    asr = data["prayer_times"]["asr"].strftime("%H:%M")
    dhuhr_tomorrow = data["tomorrow_prayer_times"]["dhuhr"].strftime("%H:%M")

    assert assist.prayer_time_answer([home], "asr", now, "en") == f"Asr is at {asr}."
    assert (
        assist.prayer_time_answer([home], "dhuhr", now, "fr")
        == f"Dhohr est à {dhuhr_tomorrow} demain."
    )
    assert (
        assist.prayer_time_answer([home], "jumua", now, "fr")
        == "La Joumou'a est à 13:30 vendredi 4 décembre 2026."
    )
    assert assist.prayer_time_answer([home], "shuruq", now, "fr").startswith(
        "Le lever du soleil est à "
    )
    # Several locations: one time per location.
    both = assist.prayer_time_answer(
        [home, _location(hass, entry, "Trip")], "asr", now, "en"
    )
    assert both.startswith(f"Asr is at {asr} in Home, ") and " in Trip." in both

    assert assist.next_prayer_answer([home], now, "en") == (
        f"The next prayer is Asr at {asr}, in "
        f"{assist.duration(int((data['prayer_times']['asr'] - now).total_seconds() // 60), 'en')}."
    )
    assert assist.duration(42, "fr") == "42 minutes"
    assert assist.duration(125, "fr") == "2 h 05"

    # 1 December 2026 is 21 Jumada al-Akhirah 1448 (Umm al-Qura); after Maghrib
    # it would be the 22nd.
    assert assist.hijri_date_answer(home, "en") == "Today is 21 Jumada al-Akhir 1448."
    assert assist.hijri_date_answer(home, "fr") == "Nous sommes le 21 Joumada al-Akhira 1448 H."

    # Ramadan 1448 starts on 8 February 2027 (Umm al-Qura).
    assert assist.next_event_answer(home, "ramadan", now, "fr") == (
        "Le Ramadan commence le 8 février 2027, dans 69 jours."
    )
    # A night starts at Maghrib of the evening before (day starting at Maghrib).
    qadr = assist.next_event_answer(home, "laylat_al_qadr", now, "en")
    assert qadr.startswith("Laylat al-Qadr starts on the evening of ")


async def test_ramadan_under_way(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    now = datetime(2027, 2, 20, 10, 0, 0, tzinfo=tz)
    freezer.move_to(now)
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _location(hass, entry, "Home")
    day = home.data["hijri_info"]["day"]
    assert assist.next_event_answer(home, "ramadan", now, "en") == (
        f"It is Ramadan: today is day {day} of the fast."
    )


async def test_intents(hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory) -> None:
    """The intents answer in the language of the request, English otherwise."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 13, 0, 0, tzinfo=tz))
    await _setup(hass, _entry(hass, ("Home", LOCATION)))
    response = await intent.async_handle(
        hass, "test", assist.INTENT_PRAYER_TIME, {"prayer": {"value": "asr"}}, language="ar"
    )
    assert response.speech["plain"]["speech"].startswith("العصر الساعة ")
    response = await intent.async_handle(
        hass, "test", assist.INTENT_HIJRI_DATE, {}, language="de"
    )
    assert response.speech["plain"]["speech"] == "Today is 21 Jumada al-Akhir 1448."
    with pytest.raises(intent.InvalidSlotInfo):
        await intent.async_handle(
            hass, "test", assist.INTENT_PRAYER_TIME, {"prayer": {"value": "witr"}}
        )


async def test_sentence_files(hass: HomeAssistant, config_dir: Path) -> None:
    """Written at setup, a file changed by the user is kept, removed with the option."""
    mine = config_dir / "custom_sentences/ar/muslim_calendar.yaml"
    mine.parent.mkdir(parents=True)
    mine.write_text("language: ar\n", encoding="utf-8")
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    for lang in ("en", "fr", "id"):
        path = config_dir / f"custom_sentences/{lang}/muslim_calendar.yaml"
        assert path.read_text(encoding="utf-8").startswith(assist.MARKER)
    assert mine.read_text(encoding="utf-8") == "language: ar\n"

    hass.config_entries.async_update_entry(
        entry, options={**SHARED, "assist_sentences": False}
    )
    await hass.async_block_till_done()
    assert not (config_dir / "custom_sentences/fr/muslim_calendar.yaml").exists()
    assert mine.exists()

    hass.config_entries.async_update_entry(entry, options=SHARED)
    await hass.async_block_till_done()
    assert (config_dir / "custom_sentences/fr/muslim_calendar.yaml").exists()
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not (config_dir / "custom_sentences/fr/muslim_calendar.yaml").exists()


@pytest.mark.parametrize(
    ("language", "sentence", "expected"),
    [
        ("en", "at what time is asr", "Asr is at "),
        ("en", "when is the next prayer", "The next prayer is Asr at "),
        ("en", "what is the hijri date", "Today is 21 Jumada al-Akhir 1448."),
        ("en", "when does ramadan start", "Ramadan starts on "),
        ("fr", "à quelle heure est la prière d'asr", "Asr est à "),
        ("fr", "à quelle heure est le maghrib ce soir", "Maghrib est à "),
        ("fr", "quand est l'icha", "Icha est à "),
        ("fr", "c'est quand le fajr", "Fajr est à "),
        ("fr", "quelle est la prochaine prière", "La prochaine prière est Asr à "),
        ("fr", "quelle est la date hégirienne", "Nous sommes le 21 Joumada al-Akhira 1448 H."),
        ("fr", "quand commence le ramadan", "Le Ramadan commence le "),
        ("fr", "dans combien de jours est l'aïd el kébir", "Aïd al-Adha est le "),
        ("fr", "quand est la nuit du destin", "Laylat al-Qadr commence le "),
        ("id", "jam berapa salat asar", "Asar pukul "),
        ("id", "kapan lebaran", "Idulfitri jatuh pada "),
        ("id", "tanggal hijriah hari ini", "Hari ini 21 Jumadilakhir 1448 H."),
        ("ar", "متى صلاة العصر", "العصر الساعة "),
        ("ar", "ما هي الصلاة القادمة", "الصلاة القادمة العصر"),
        ("ar", "ما هو التاريخ الهجري", "اليوم 21 جمادى الآخرة 1448 هـ."),
        ("ar", "متى يبدأ رمضان", "يبدأ رمضان يوم "),
    ],
)
async def test_local_agent(
    hass: HomeAssistant,
    time_zone,
    freezer: FrozenDateTimeFactory,
    language: str,
    sentence: str,
    expected: str,
) -> None:
    """The sentences written for the local agent of Assist reach the intents."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 13, 0, 0, tzinfo=tz))
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(hass, "conversation", {})
    await _setup(hass, _entry(hass, ("Home", LOCATION)))
    result = await conversation.async_converse(
        hass, sentence, None, Context(), language=language
    )
    speech = result.response.speech["plain"]["speech"]
    assert result.response.intent is not None, speech
    assert speech.startswith(expected), speech


# ---------------------------------------------------------------- adhan player

SPEAKER = "media_player.living_room"
RADIO = "media_player.kitchen"
ADHAN = {"media_content_id": "media-source://media_source/local/adhan.mp3", "media_content_type": "audio/mpeg"}
ADHAN_FAJR = {"media_content_id": "media-source://media_source/local/fajr.mp3", "media_content_type": "audio/mpeg"}
ANNOUNCE = 1 << 20  # MediaPlayerEntityFeature.MEDIA_ANNOUNCE


def _players(hass: HomeAssistant) -> dict[str, list]:
    """A speaker that announces (at 20 %), a radio that only pauses (playing)."""
    from homeassistant.components.media_player import MediaPlayerEntityFeature as F

    hass.states.async_set(
        SPEAKER,
        "idle",
        {"supported_features": F.PLAY_MEDIA | F.VOLUME_SET | F.MEDIA_ANNOUNCE, "volume_level": 0.2},
    )
    hass.states.async_set(
        RADIO,
        "playing",
        {"supported_features": F.PLAY_MEDIA | F.PAUSE, "media_content_id": "radio"},
    )
    from pytest_homeassistant_custom_component.common import async_mock_service

    return {
        service: async_mock_service(hass, "media_player", service)
        for service in ("play_media", "volume_set", "media_pause")
    }


ADHAN_LOCATION = {
    **LOCATION,
    "adhan_players": [SPEAKER, RADIO],
    "adhan_media": ADHAN,
    "adhan_media_fajr": ADHAN_FAJR,
    "adhan_volume": 40,
}


async def test_adhan_played(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Dhuhr in Angers on 1 December 2026 at 12:52: the speaker announces the
    adhan at 40 %, then goes back to 20 %; the radio is paused first."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 51, 0, tzinfo=tz))
    calls = _players(hass)
    await _setup(hass, _entry(hass, ("Home", ADHAN_LOCATION)))

    freezer.move_to(datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    played = {c.data["entity_id"]: c.data for c in calls["play_media"]}
    assert played[SPEAKER]["media_content_id"] == ADHAN["media_content_id"]
    assert played[SPEAKER]["announce"] is True
    assert "announce" not in played[RADIO]
    assert [c.data["entity_id"] for c in calls["media_pause"]] == [RADIO]
    assert [(c.data["entity_id"], c.data["volume_level"]) for c in calls["volume_set"]] == [
        (SPEAKER, 0.4)
    ]

    # The speaker plays the adhan, then stops: the volume is set back.
    hass.states.async_set(
        SPEAKER, "playing", {**hass.states.get(SPEAKER).attributes, "media_content_id": ADHAN["media_content_id"]}
    )
    await hass.async_block_till_done()
    hass.states.async_set(SPEAKER, "idle", hass.states.get(SPEAKER).attributes)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert [(c.data["entity_id"], c.data["volume_level"]) for c in calls["volume_set"]] == [
        (SPEAKER, 0.4),
        (SPEAKER, 0.2),
    ]


async def test_adhan_fajr_and_switch(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Fajr has its own adhan; a prayer whose switch is off plays nothing."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 2, 4, 0, 0, tzinfo=tz))
    calls = _players(hass)
    entry = _entry(hass, ("Home", {**ADHAN_LOCATION, "adhan_volume": 0}))
    await _setup(hass, entry)
    coordinator = entry.runtime_data[_sub(entry, "Home")]
    fajr = coordinator.data["prayer_times"]["fajr"]
    freezer.move_to(fajr)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert {c.data["media_content_id"] for c in calls["play_media"]} == {
        ADHAN_FAJR["media_content_id"]
    }
    assert calls["volume_set"] == []

    dhuhr = _state(hass, "switch", f"{_sub(entry, 'Home')}_adhan_dhuhr").entity_id
    await hass.services.async_call("switch", "turn_off", {"entity_id": dhuhr}, blocking=True)
    count = len(calls["play_media"])
    freezer.move_to(coordinator.data["prayer_times"]["dhuhr"])
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(calls["play_media"]) == count


async def test_unavailable_player(hass: HomeAssistant, time_zone) -> None:
    """A player that is off the network is skipped, without error."""
    from pytest_homeassistant_custom_component.common import async_mock_service

    calls = async_mock_service(hass, "media_player", "play_media")
    hass.states.async_set(SPEAKER, "unavailable")
    entry = _entry(hass, ("Home", {**ADHAN_LOCATION, "adhan_players": [SPEAKER]}))
    await _setup(hass, entry)
    await entry.runtime_data[_sub(entry, "Home")].adhan.async_play("asr")
    assert calls == []


async def test_play_adhan_action(
    hass: HomeAssistant, time_zone, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The action plays at once, whatever the switch; it fails without players.
    The speaker never reports the adhan: its volume is set back after the
    longest wait."""
    from homeassistant.exceptions import ServiceValidationError

    from custom_components.muslim_calendar import adhan

    monkeypatch.setattr(adhan, "ADHAN_MAX_SECONDS", 0.05)

    calls = _players(hass)
    entry = _entry(hass, ("Home", ADHAN_LOCATION), ("Trip", LOCATION))
    await _setup(hass, entry)
    await hass.services.async_call(DOMAIN, "play_adhan", {"prayer": "fajr"}, blocking=True)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert {c.data["media_content_id"] for c in calls["play_media"]} == {
        ADHAN_FAJR["media_content_id"]
    }
    assert [c.data["volume_level"] for c in calls["volume_set"]] == [0.4, 0.2]
    trip = entry.runtime_data[_sub(entry, "Trip")].device_id
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "play_adhan", {"device_id": trip}, blocking=True
        )
