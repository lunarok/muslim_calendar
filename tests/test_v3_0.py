"""Version 3.0: actions at a prayer, text notification, other players paused
during the adhan.

Times are those of Angers (UOIF) on 1 December 2026: Dhuhr at 12:52, its
iqamah at 13:02 (see test_v2_7_1). Every example is generic: no person,
address or account.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant import config_entries
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.muslim_calendar import names, prayer_actions
from custom_components.muslim_calendar.const import DOMAIN
from custom_components.muslim_calendar.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .test_v2_5 import LOCATION, SHARED, _setup, _state

SPEAKER = "media_player.living_room"
TV = "media_player.tv"
NOTIFY = "notify.family_chat"
MEDIA = {
    "media_content_id": "media-source://media_source/local/adhan.mp3",
    "media_content_type": "audio/mpeg",
}
RECORD = {
    "action": "test.record",
    "data": {
        "prayer": "{{ prayer }}",
        "name": "{{ prayer_name }}",
        "label": "{{ prayer_label }}",
        "kind": "{{ kind }}",
        "offset": "{{ offset }}",
        "time": "{{ time.strftime('%H:%M') }}",
        "at": "{{ at.strftime('%H:%M') }}",
        "location": "{{ location }}",
        "enabled": "{{ adhan_enabled }}",
        "hijri": "{{ hijri_date }}",
        "next": "{{ next_prayer.prayer }}",
    },
}


def _rule(location_id: str | None, prayer: str, moment: str = "adhan", **extra) -> dict:
    return {
        "location_id": location_id,
        "prayer": prayer,
        "moment": moment,
        "offset": extra.pop("offset", 0),
        "only_if_adhan_enabled": extra.pop("only_if_adhan_enabled", True),
        "actions": extra.pop("actions", [RECORD]),
    }


def _entry(
    hass: HomeAssistant, settings: dict | None = None, rules: list[tuple[str, dict]] = ()
) -> MockConfigEntry:
    """One location, "Home", and rules that follow it (location_id None)."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Muslim Calendar",
        version=2,
        minor_version=1,
        options=SHARED,
        subentries_data=[
            ConfigSubentryData(
                data=settings or LOCATION, subentry_type="location", title="Home", unique_id=None
            )
        ],
    )
    entry.add_to_hass(hass)
    home = next(iter(entry.subentries))
    for title, data in rules:
        hass.config_entries.async_add_subentry(
            entry,
            config_entries.ConfigSubentry(
                data={**data, "location_id": data["location_id"] or home},
                subentry_type="prayer_action",
                title=title,
                unique_id=None,
            ),
        )
    return entry


def _home(entry: MockConfigEntry) -> str:
    return next(
        s.subentry_id for s in entry.subentries.values() if s.subentry_type == "location"
    )


async def _at(hass: HomeAssistant, freezer: FrozenDateTimeFactory, when: datetime) -> None:
    freezer.move_to(when)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


def _tz():
    return dt_util.get_default_time_zone()


# ---------------------------------------------------------------- names


def test_prayer_labels() -> None:
    assert names.prayer_label("fajr", "en") == "🌌 Fajr"
    assert names.prayer_label("fajr", "en", True) == "🌌 Fajr (Subuh)"
    assert names.prayer_label("dhuhr", "fr", True) == "☀️ Dhuhr (Zuhur)"
    assert names.prayer_label("asr", "fr", True) == "🌤️ Asr"
    assert names.prayer_label("maghrib", "fr", True) == "🌇 Maghrib"
    assert names.prayer_label("isha", "en", True) == "🌙 Isha (Isya)"
    assert names.prayer_label("jumua", "en", True) == "🕌 Jumu'a"
    # Already the local name in Indonesian: not repeated.
    assert names.prayer_label("fajr", "id", True) == "🌌 Subuh"
    assert names.prayer_name("shuruq", "ar") == "الشروق"


# ---------------------------------------------------------------- actions


async def test_actions_at_adhan_iqamah_and_offset(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """A rule runs at the adhan, another at the iqamah, another 15 minutes
    before Maghrib, and one at Shuruq, with their variables."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    calls = async_mock_service(hass, "test", "record")
    entry = _entry(
        hass,
        rules=[
            ("Dhuhr adhan", _rule(None, "dhuhr")),
            ("Dhuhr iqamah", _rule(None, "dhuhr", "iqamah")),
            ("Before Maghrib", _rule(None, "maghrib", "offset", offset=-15)),
            ("Shuruq", _rule(None, "shuruq")),
        ],
    )
    await _setup(hass, entry)
    coordinator = entry.runtime_data[_home(entry)]

    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert len(calls) == 1
    data = calls[0].data
    assert data["prayer"] == "dhuhr"
    assert data["name"] == "Dhuhr"
    assert data["label"] == "☀️ Dhuhr"
    assert data["kind"] == "adhan"
    assert data["time"] == "12:52"
    assert data["location"] == "Home"
    assert data["enabled"] is True
    assert data["next"] == "asr"
    assert data["hijri"]

    await _at(hass, freezer, datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    assert len(calls) == 2
    assert calls[1].data["kind"] == "iqamah"
    # The time of the prayer, and of the iqamah.
    assert calls[1].data["time"] == "12:52"
    assert calls[1].data["at"] == "13:02"

    maghrib = coordinator.data["prayer_times"]["maghrib"]
    await _at(hass, freezer, maghrib - timedelta(minutes=15))
    assert len(calls) == 3
    assert calls[2].data["kind"] == "offset"
    assert calls[2].data["offset"] == -15
    assert calls[2].data["time"] == maghrib.astimezone(tz).strftime("%H:%M")

    shuruq = coordinator.data["tomorrow_prayer_times"]["shuruq"]
    await _at(hass, freezer, shuruq)
    assert [c.data["prayer"] for c in calls][-1] == "shuruq"

    diag = await async_get_config_entry_diagnostics(hass, entry)
    rules = {r["name"]: r for r in diag["locations"][0]["rules"]}
    assert rules["Dhuhr adhan"]["runs"] == 1
    assert rules["Dhuhr adhan"]["last_error"] is None
    assert rules["Before Maghrib"]["valid"] is True


async def test_nothing_replays_at_start_or_reload(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Home Assistant starts (or the entry reloads) one minute after the
    adhan of Dhuhr: neither the actions nor the notification run for it."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 53, 30, tzinfo=tz))
    calls = async_mock_service(hass, "test", "record")
    sent = async_mock_service(hass, "notify", "send_message")
    entry = _entry(
        hass,
        {**LOCATION, "notify_entities": [NOTIFY]},
        rules=[("Dhuhr adhan", _rule(None, "dhuhr"))],
    )
    await _setup(hass, entry)
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 54, 0, tzinfo=tz))
    assert calls == [] and sent == []

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 55, 0, tzinfo=tz))
    assert calls == [] and sent == []


async def test_switch_off_mutes_actions_and_notification(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """With the adhan of Dhuhr off: no adhan, no notification, and only the
    rule that doesn't follow the switch runs."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    calls = async_mock_service(hass, "test", "record")
    sent = async_mock_service(hass, "notify", "send_message")
    played = async_mock_service(hass, "media_player", "play_media")
    hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})
    entry = _entry(
        hass,
        {
            **LOCATION,
            "adhan_players": [SPEAKER],
            "adhan_media": [MEDIA],
            "notify_entities": [NOTIFY],
        },
        rules=[
            ("Follows the switch", _rule(None, "dhuhr")),
            ("Always", _rule(None, "dhuhr", only_if_adhan_enabled=False)),
        ],
    )
    await _setup(hass, entry)
    switch = _state(hass, "switch", f"{_home(entry)}_adhan_dhuhr")
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": switch.entity_id}, blocking=True
    )
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert played == []
    assert sent == []
    assert len(calls) == 1
    assert calls[0].data["enabled"] is False


async def test_failing_action_blocks_nothing(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """An action that fails is logged: the next action of the rule, the other
    rules, the adhan and the notification still run."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))

    async def _fail(call: ServiceCall) -> None:
        raise HomeAssistantError("cover offline")

    hass.services.async_register("test", "fail", _fail)
    calls = async_mock_service(hass, "test", "record")
    sent = async_mock_service(hass, "notify", "send_message")
    played = async_mock_service(hass, "media_player", "play_media")
    hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})
    entry = _entry(
        hass,
        {
            **LOCATION,
            "adhan_players": [SPEAKER],
            "adhan_media": [MEDIA],
            "notify_entities": [NOTIFY],
        },
        rules=[
            ("Shutters", _rule(None, "dhuhr", actions=[{"action": "test.fail"}, RECORD])),
            ("Lights", _rule(None, "dhuhr")),
        ],
    )
    await _setup(hass, entry)
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert len(played) == 1
    assert len(sent) == 1
    assert len(calls) == 2


async def test_invalid_actions_are_reported(
    hass: HomeAssistant, time_zone
) -> None:
    entry = _entry(
        hass, rules=[("Broken", _rule(None, "dhuhr", actions=[{"not_an_action": True}]))]
    )
    await _setup(hass, entry)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    (rule,) = diag["locations"][0]["rules"]
    assert rule["valid"] is False
    assert rule["last_error"].startswith("Invalid actions")


# ---------------------------------------------------------------- notification


async def test_notification_message_and_retry(
    hass: HomeAssistant,
    time_zone,
    freezer: FrozenDateTimeFactory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The default message, sent again after a failure of the service."""
    monkeypatch.setattr(prayer_actions, "NOTIFY_RETRY_SECONDS", 0)
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    attempts: list[ServiceCall] = []

    async def _flaky(call: ServiceCall) -> None:
        attempts.append(call)
        if len(attempts) < 3:
            raise HomeAssistantError("network")

    hass.services.async_register("notify", "send_message", _flaky)
    entry = _entry(
        hass,
        {**LOCATION, "notify_entities": [NOTIFY], "notify_local_names": True},
    )
    await _setup(hass, entry)
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert len(attempts) == 3
    assert attempts[-1].data["message"] == "🕌 Adhan · ☀️ Dhuhr (Zuhur) · 12:52"
    assert attempts[-1].data["entity_id"] == [NOTIFY]
    diag = await async_get_config_entry_diagnostics(hass, entry)
    notification = diag["locations"][0]["notification"]
    assert notification["runs"] == 1
    assert notification["errors"] == 2
    # Targets are redacted.
    assert diag["locations"][0]["subentry"]["data"]["notify_entities"] == "**REDACTED**"


async def test_notification_gives_up(
    hass: HomeAssistant,
    time_zone,
    freezer: FrozenDateTimeFactory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(prayer_actions, "NOTIFY_RETRY_SECONDS", 0)
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    attempts: list[ServiceCall] = []

    async def _down(call: ServiceCall) -> None:
        attempts.append(call)
        raise HomeAssistantError("down")

    hass.services.async_register("notify", "send_message", _down)
    entry = _entry(hass, {**LOCATION, "notify_entities": [NOTIFY]})
    await _setup(hass, entry)
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert len(attempts) == 3


async def test_notification_action_iqamah_reminder_daily(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """An action of the user as target, the iqamah, a reminder 10 minutes
    before and the times of the day at 07:00; Jumu'a and Asr not chosen."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 6, 58, 0, tzinfo=tz))
    calls = async_mock_service(hass, "test", "record")
    entry = _entry(
        hass,
        {
            **LOCATION,
            "notify_action": [
                {"action": "test.record", "data": {"text": "{{ message }}", "kind": "{{ kind }}"}}
            ],
            "notify_calls": ["dhuhr_adhan", "dhuhr_iqamah"],
            "notify_reminder": 10,
            "notify_daily_time": "07:00",
        },
    )
    await _setup(hass, entry)

    await _at(hass, freezer, datetime(2026, 12, 1, 7, 0, 0, tzinfo=tz))
    assert len(calls) == 1
    daily = calls[0].data["text"]
    assert daily.splitlines()[0].startswith("🕌 ")
    assert "☀️ Dhuhr · 12:52" in daily
    assert "🌅 Shuruq · " in daily

    await _at(hass, freezer, datetime(2026, 12, 1, 12, 42, 0, tzinfo=tz))
    assert calls[-1].data["text"] == "⏳ ☀️ Dhuhr · 12:52 (−10 min)"
    assert calls[-1].data["kind"] == "reminder"
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    await _at(hass, freezer, datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    assert [c.data["text"] for c in calls[-2:]] == [
        "🕌 Adhan · ☀️ Dhuhr · 12:52",
        "🕌 Iqamah · ☀️ Dhuhr · 13:02",
    ]
    asr = entry.runtime_data[_home(entry)].data["prayer_times"]["asr"]
    count = len(calls)
    await _at(hass, freezer, asr)
    assert len(calls) == count


# ---------------------------------------------------------------- other players


async def test_pause_and_resume_other_players(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """The TV that plays a video is paused during the adhan, then played
    again when the adhan ends; a TV that is off is left alone."""
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})
    hass.states.async_set(TV, "playing", {"supported_features": 1 | 16384})
    hass.states.async_set("media_player.bedroom", "off", {"supported_features": 1})
    order: list[str] = []

    async def _play_media(call: ServiceCall) -> None:
        order.append("adhan")
        hass.states.async_set(
            SPEAKER, "playing", {"supported_features": 512, "media_content_id": MEDIA["media_content_id"]}
        )
        # The adhan ends a moment later (the clock is frozen: no timer).
        async def _end() -> None:
            for _ in range(5):
                await asyncio.sleep(0)
            hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})

        hass.async_create_background_task(_end(), "end of the adhan")

    async def _pause(call: ServiceCall) -> None:
        order.append(f"pause {call.data['entity_id']}")
        hass.states.async_set(TV, "paused", {"supported_features": 1 | 16384})

    async def _play(call: ServiceCall) -> None:
        order.append(f"play {call.data['entity_id']}")

    hass.services.async_register("media_player", "play_media", _play_media)
    hass.services.async_register("media_player", "media_pause", _pause)
    hass.services.async_register("media_player", "media_play", _play)
    entry = _entry(
        hass,
        {
            **LOCATION,
            "adhan_players": [SPEAKER],
            "adhan_media": [MEDIA],
            "adhan_pause_players": [TV, "media_player.bedroom", SPEAKER],
            "adhan_resume": True,
        },
    )
    await _setup(hass, entry)
    player = entry.runtime_data[_home(entry)].adhan
    # The speaker of the adhan is not paused by this list.
    assert player.pause_players == [TV, "media_player.bedroom"]

    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert order == [f"pause {TV}", "adhan", f"play {TV}"]


async def test_pause_without_resume(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = _tz()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 0, tzinfo=tz))
    hass.states.async_set(SPEAKER, "idle", {"supported_features": 512})
    hass.states.async_set(TV, "playing", {"supported_features": 1 | 16384})
    async_mock_service(hass, "media_player", "play_media")
    paused = async_mock_service(hass, "media_player", "media_pause")
    resumed = async_mock_service(hass, "media_player", "media_play")
    entry = _entry(
        hass,
        {**LOCATION, "adhan_players": [SPEAKER], "adhan_media": [MEDIA], "adhan_pause_players": [TV]},
    )
    await _setup(hass, entry)
    await _at(hass, freezer, datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    assert [c.data["entity_id"] for c in paused] == [TV]
    assert resumed == []


# ---------------------------------------------------------------- migration


async def test_entry_of_2_8_loads_unchanged(hass: HomeAssistant, time_zone) -> None:
    """A location of 2.8 has no notification, no rule and no other player:
    nothing more happens than before."""
    entry = _entry(hass, {**LOCATION, "adhan_players": [SPEAKER], "adhan_media": [MEDIA]})
    await _setup(hass, entry)
    coordinator = entry.runtime_data[_home(entry)]
    assert coordinator.automations.rules == []
    assert coordinator.automations.notify_configured is False
    assert coordinator.adhan.pause_players == []
    assert coordinator.adhan.resume is False
    assert (entry.version, entry.minor_version) == (2, 1)


async def test_rule_of_a_removed_location(hass: HomeAssistant, time_zone) -> None:
    entry = _entry(hass, rules=[("Orphan", _rule("gone", "fajr"))])
    await _setup(hass, entry)
    assert entry.runtime_data[_home(entry)].automations.rules == []


# ---------------------------------------------------------------- config flow


async def test_add_and_change_an_action(hass: HomeAssistant, time_zone) -> None:
    entry = _entry(hass)
    await _setup(hass, entry)
    home = _home(entry)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "prayer_action"), context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    form = {
        "location_id": home,
        "prayer": "jumua",
        "moment": "iqamah",
        "offset": 0,
        "only_if_adhan_enabled": True,
        "actions": [],
    }
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], form)
    assert result["errors"] == {"moment": "no_iqamah", "actions": "no_actions"}

    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {**form, "prayer": "isha", "moment": "offset", "offset": 30,
         "actions": [{"action": "light.turn_off", "target": {"entity_id": "light.terrace"}}]},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    rule = next(s for s in entry.subentries.values() if s.subentry_type == "prayer_action")
    assert rule.title == "Isha +30 min"
    assert rule.data["offset"] == 30
    assert rule.data["location_id"] == home
    # The entry reloaded with the rule.
    assert [r.name for r in entry.runtime_data[home].automations.rules] == ["Isha +30 min"]

    result = await entry.start_subentry_reconfigure_flow(hass, rule.subentry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {**form, "name": "Terrace off", "prayer": "isha", "moment": "offset", "offset": 0,
         "actions": [{"action": "light.turn_off"}]},
    )
    assert result["errors"] == {"offset": "offset_zero"}
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {**form, "name": "Terrace off", "prayer": "maghrib", "moment": "adhan",
         "actions": [{"action": "light.turn_on"}]},
    )
    assert result["reason"] == "reconfigure_successful"
    assert entry.subentries[rule.subentry_id].title == "Terrace off"


async def test_notification_section(hass: HomeAssistant) -> None:
    """Default messages are not stored; cleared targets are removed."""
    from .test_config_flow import FORM

    entry = MockConfigEntry(domain=DOMAIN, version=2, minor_version=1, options=SHARED)
    entry.add_to_hass(hass)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "location"), context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            **FORM,
            "adhan": {"adhan_volume": 0, "adhan_pause_players": [TV], "adhan_resume": True},
            "notification": {
                "notify_entities": [NOTIFY],
                "notify_calls": ["isha_adhan", "fajr_adhan"],
                "notify_message": "🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}",
                "notify_iqamah_message": "Iqamah {{ prayer_name }}",
                "notify_daily_time": "06:30:00",
            },
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    (location,) = entry.subentries.values()
    data = location.data
    assert data["notify_entities"] == [NOTIFY]
    assert data["notify_calls"] == ["fajr_adhan", "isha_adhan"]
    assert "notify_message" not in data
    assert data["notify_iqamah_message"] == "Iqamah {{ prayer_name }}"
    assert data["notify_daily_time"] == "06:30"
    assert data["adhan_pause_players"] == [TV]
    assert data["adhan_resume"] is True

    result = await entry.start_subentry_reconfigure_flow(hass, location.subentry_id)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {**FORM, "notification": {}}
    )
    assert result["reason"] == "reconfigure_successful"
    data = entry.subentries[location.subentry_id].data
    assert "notify_entities" not in data
    assert "adhan_pause_players" not in data
    # The form shows the stored message: it is kept.
    assert data["notify_iqamah_message"] == "Iqamah {{ prayer_name }}"
    assert data["notify_calls"] == ["fajr_adhan", "isha_adhan"]
