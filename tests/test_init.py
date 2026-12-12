"""Setup, migration, entities kept from version 2.0, and the card."""

from __future__ import annotations

from datetime import datetime
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.muslim_calendar.const import DOMAIN

from .conftest import V2_DATA

# Unique IDs of version 2.0: they must not change.
V2_UNIQUE_IDS = {
    "muslim_calendar_prayer_0_prayer_times_fajr",
    "muslim_calendar_prayer_1_prayer_times_shuruq",
    "muslim_calendar_prayer_2_prayer_times_dhuhr",
    "muslim_calendar_prayer_3_prayer_times_asr",
    "muslim_calendar_prayer_4_prayer_times_maghrib",
    "muslim_calendar_prayer_5_prayer_times_isha",
    "muslim_calendar_iqamah_0_fajr",
    "muslim_calendar_iqamah_1_dhuhr",
    "muslim_calendar_iqamah_2_asr",
    "muslim_calendar_iqamah_3_maghrib",
    "muslim_calendar_iqamah_4_isha",
    "muslim_calendar_special_imsak",
    "muslim_calendar_special_tahajud",
    "muslim_calendar_next_prayer",
    "muslim_calendar_next_prayer_time",
    "muslim_calendar_tomorrow_imsak",
    "muslim_calendar_tomorrow_prayers",
    "muslim_calendar_hijri_date",
    "muslim_calendar_tomorrow_hijri_date",
    "muslim_calendar_next_months",
    "muslim_calendar_events",
    "muslim_calendar_qibla_direction",
    "muslim_calendar_calendar",
}
# Added in 2.2 and 2.3.
NEW_UNIQUE_IDS = {"muslim_calendar_hijri_month", "muslim_calendar_makruh_time"}


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_unique_ids_and_migration(
    hass: HomeAssistant, time_zone, v2_entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Entities keep their IDs; stale options are cleared, data stays in effect."""
    freezer.move_to(datetime(2026, 12, 1, 20, 0, tzinfo=dt_util.get_default_time_zone()))
    await _setup(hass, v2_entry)
    assert v2_entry.state is ConfigEntryState.LOADED
    # 2.5: one entry, the location is a subentry with the settings of 2.0
    # (stale options cleared), the shared settings are in the options.
    assert (v2_entry.version, v2_entry.minor_version) == (2, 1)
    assert v2_entry.title == "Muslim Calendar"
    assert v2_entry.data == {}
    # 2.3: the first entry keeps its IDs, and its Hijri day starts at midnight.
    assert v2_entry.options == {"hijri_day_start": "midnight"}
    (location,) = v2_entry.subentries.values()
    assert location.title == "Muslim Calendar (Custom)"
    assert location.data["method"] == "france"
    assert location.data["unique_id_prefix"] == "muslim_calendar"
    assert location.data["device_identifier"] == "muslim_calendar_custom"
    assert "hijri_day_start" not in location.data

    registry = er.async_get(hass)
    entries = er.async_entries_for_config_entry(registry, v2_entry.entry_id)
    assert {e.unique_id for e in entries} >= V2_UNIQUE_IDS | NEW_UNIQUE_IDS
    assert {e.config_subentry_id for e in entries} == {location.subentry_id}

    by_uid = {e.unique_id: e.entity_id for e in entries}
    fajr = hass.states.get(by_uid["muslim_calendar_prayer_0_prayer_times_fajr"])
    assert dt_util.as_local(dt_util.parse_datetime(fajr.state)).strftime("%H:%M") == "07:16"
    # Tomorrow's sensors are dated tomorrow (they were dated today before 2.1).
    imsak = hass.states.get(by_uid["muslim_calendar_tomorrow_imsak"])
    assert dt_util.as_local(dt_util.parse_datetime(imsak.state)).day == 2
    nxt = hass.states.get(by_uid["muslim_calendar_next_prayer"])
    assert nxt.state == "Fajr"
    assert nxt.attributes["next_prayer_time"] == "07:17"
    hijri = hass.states.get(by_uid["muslim_calendar_hijri_date"])
    assert hijri.state == "21 Jumada al-Akhir 1448"
    assert hijri.attributes["hijri_date_arabic"] == "21 جمادى الآخرة 1448 هـ"
    month = hass.states.get(by_uid["muslim_calendar_hijri_month"])
    assert month.state == "jumada_al_akhir"
    assert month.attributes["hijri_month"] == 6


async def test_next_prayer_follows_the_clock(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """The next prayer changes at the minute, not at the next hourly refresh."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 50, 30, tzinfo=tz))
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, "muslim_calendar_next_prayer"
    )
    assert hass.states.get(entity_id).state == "Dhuhr"

    freezer.move_to(datetime(2026, 12, 1, 12, 53, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "Asr"


async def test_location_change_applies(hass: HomeAssistant, time_zone) -> None:
    """A change of a location reloads the entry with its settings."""
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    (location,) = entry.subentries.values()
    with patch(
        "custom_components.muslim_calendar.coordinator.calc.compute_day",
        wraps=__import__(
            "custom_components.muslim_calendar.calculations", fromlist=["compute_day"]
        ).compute_day,
    ) as compute:
        hass.config_entries.async_update_subentry(
            entry, location, data={**location.data, "method": "mwl"}
        )
        await hass.async_block_till_done()
    assert compute.call_args.args[0].method == "mwl"
    # The entities are still those of version 2.0.
    assert er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, "muslim_calendar_next_prayer"
    )


async def test_unload(hass: HomeAssistant, time_zone) -> None:
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_names_in_arabic(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """States of the Hijri date and events in Arabic; attributes stay English."""
    freezer.move_to(datetime(2026, 12, 1, 20, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = MockConfigEntry(
        domain=DOMAIN, data={**V2_DATA, "names_language": "ar"}, minor_version=2
    )
    # names_language is a shared setting since 2.5
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    registry = er.async_get(hass)

    def state(uid: str):
        return hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, uid))

    assert state("muslim_calendar_hijri_date").state == "21 جمادى الآخرة 1448 هـ"
    assert state("muslim_calendar_next_months").state == "رجب"
    events = state("muslim_calendar_events")
    assert events.state == "الإسراء والمعراج"
    assert events.attributes["next_event_name"] == "Al-Isra wal-Miraj"
    calendar = registry.async_get_entity_id("calendar", DOMAIN, "muslim_calendar_calendar")
    assert hass.states.get(calendar).attributes["message"] == "بداية رجب"
