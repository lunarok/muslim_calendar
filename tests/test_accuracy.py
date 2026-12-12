"""Version 2.3: entries side by side, live position, Hijri day at Maghrib,
calendar on demand, makruh binary sensor, diagnostics."""

from __future__ import annotations

from datetime import datetime, timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.components.diagnostics import (
    get_diagnostics_for_config_entry,
)

from custom_components.muslim_calendar.const import DOMAIN

from .conftest import V2_DATA

NEW = {**V2_DATA, "hijri_day_start": "maghrib"}


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _entity(hass: HomeAssistant, domain: str, unique_id: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(domain, DOMAIN, unique_id)
    assert entity_id, unique_id
    return entity_id


async def test_two_entries_side_by_side(hass: HomeAssistant, time_zone) -> None:
    """The entry of 2.2 keeps its IDs and device; a new one gets its own."""
    old = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    await _setup(hass, old)
    new = MockConfigEntry(domain=DOMAIN, data={**NEW, "method": "mwl"}, minor_version=3)
    await _setup(hass, new)

    registry = er.async_get(hass)
    old_ids = {e.unique_id for e in er.async_entries_for_config_entry(registry, old.entry_id)}
    new_ids = {e.unique_id for e in er.async_entries_for_config_entry(registry, new.entry_id)}
    assert "muslim_calendar_next_prayer" in old_ids
    assert f"{new.entry_id}_next_prayer" in new_ids
    assert len(new_ids) == len(old_ids) - 1  # no deprecated makruh sensor
    devices = dr.async_get(hass)
    assert devices.async_get_device(identifiers={(DOMAIN, "muslim_calendar_custom")})
    assert devices.async_get_device(identifiers={(DOMAIN, new.entry_id)})


async def test_second_entry_of_2_2_is_migrated_to_its_own_ids(
    hass: HomeAssistant, time_zone
) -> None:
    """Before 2.3 a second entry shared the device and could not create its
    entities. It now gets its own device and IDs; the first keeps its own."""
    first = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    await _setup(hass, first)
    second = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    second.add_to_hass(hass)
    devices = dr.async_get(hass)
    shared = devices.async_get_device(identifiers={(DOMAIN, "muslim_calendar_custom")})
    devices.async_update_device(shared.id, add_config_entry_id=second.entry_id)

    assert await hass.config_entries.async_setup(second.entry_id)
    await hass.async_block_till_done()
    assert first.data["legacy_unique_ids"] is True
    assert second.data["legacy_unique_ids"] is False
    shared = devices.async_get_device(identifiers={(DOMAIN, "muslim_calendar_custom")})
    assert shared.config_entries == {first.entry_id}
    _entity(hass, "sensor", f"{second.entry_id}_prayer_0_prayer_times_fajr")


async def test_times_follow_a_moving_person(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Qibla and times change when the person moves, not an hour later."""
    hass.states.async_set("person.traveller", "home", {"latitude": 47.47, "longitude": -0.55})
    entry = MockConfigEntry(
        domain=DOMAIN, data={**NEW, "location": "person.traveller"}, minor_version=3
    )
    await _setup(hass, entry)
    qibla = _entity(hass, "sensor", f"{entry.entry_id}_qibla_direction")
    before = float(hass.states.get(qibla).state)

    # A few metres: nothing to do.
    hass.states.async_set("person.traveller", "home", {"latitude": 47.471, "longitude": -0.551})
    await hass.async_block_till_done()
    assert float(hass.states.get(qibla).state) == before

    # Jakarta.
    hass.states.async_set("person.traveller", "away", {"latitude": -6.2, "longitude": 106.8})
    await hass.async_block_till_done()
    freezer.tick(timedelta(seconds=15))  # debouncer of the coordinator
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert round(float(hass.states.get(qibla).state)) == 295


async def test_hijri_date_changes_at_maghrib(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Angers, 1 December 2026 (UOIF): Maghrib at 17:14."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 17, 13, 30, tzinfo=tz))
    entry = MockConfigEntry(domain=DOMAIN, data=NEW, minor_version=3)
    await _setup(hass, entry)
    hijri = _entity(hass, "sensor", f"{entry.entry_id}_hijri_date")
    tomorrow = _entity(hass, "sensor", f"{entry.entry_id}_tomorrow_hijri_date")
    assert hass.states.get(hijri).state == "21 Jumada al-Akhir 1448"

    freezer.move_to(datetime(2026, 12, 1, 17, 14, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(hijri).state == "22 Jumada al-Akhir 1448"
    assert hass.states.get(tomorrow).state == "23 Jumada al-Akhir 1448"


async def test_entry_of_2_2_keeps_midnight(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 1, 20, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    await _setup(hass, entry)
    hijri = _entity(hass, "sensor", "muslim_calendar_hijri_date")
    assert hass.states.get(hijri).state == "21 Jumada al-Akhir 1448"


async def test_calendar_past_and_nights(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Past months are listed, and Laylat al-Qadr starts the evening before."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 0, tzinfo=tz))
    entry = MockConfigEntry(domain=DOMAIN, data=NEW, minor_version=3)
    await _setup(hass, entry)
    calendar = _entity(hass, "calendar", f"{entry.entry_id}_calendar")

    async def events(start: datetime, end: datetime) -> list[dict]:
        result = await hass.services.async_call(
            "calendar",
            "get_events",
            {"entity_id": calendar, "start_date_time": start, "end_date_time": end},
            blocking=True,
            return_response=True,
        )
        return result[calendar]["events"]

    past = await events(datetime(2025, 3, 1, tzinfo=tz), datetime(2025, 4, 1, tzinfo=tz))
    assert "Eid al-Fitr" in {ev["summary"] for ev in past}

    night = await events(datetime(2027, 3, 5, tzinfo=tz), datetime(2027, 3, 7, tzinfo=tz))
    qadr = next(ev for ev in night if ev["summary"] == "Laylat al-Qadr")
    assert qadr["start"].startswith("2027-03-05T18:")
    assert qadr["end"].startswith("2027-03-06T0")


async def test_makruh_binary_sensor_and_deprecation(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 45, tzinfo=tz))
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    await _setup(hass, entry)
    binary = hass.states.get(_entity(hass, "binary_sensor", "muslim_calendar_makruh_time"))
    assert binary.state == "on"
    assert binary.attributes["current"] == "istiwa"
    old = hass.states.get(_entity(hass, "sensor", "muslim_calendar_makruh_ibadah"))
    assert old.state == "1"
    assert old.attributes["current"] == "istiwa"
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"deprecated_makruh_sensor_{entry.entry_id}")
    assert issue is not None
    assert issue.translation_placeholders["new"] == binary.entity_id


async def test_imsak_option(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 1, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = MockConfigEntry(domain=DOMAIN, data={**NEW, "imsak_offset": 20}, minor_version=3)
    await _setup(hass, entry)
    imsak = hass.states.get(_entity(hass, "sensor", f"{entry.entry_id}_special_imsak"))
    assert dt_util.as_local(dt_util.parse_datetime(imsak.state)).strftime("%H:%M") == "06:56"


async def test_diagnostics(hass: HomeAssistant, hass_client, time_zone) -> None:
    entry = MockConfigEntry(domain=DOMAIN, data=NEW, minor_version=3)
    await _setup(hass, entry)
    diag = await get_diagnostics_for_config_entry(hass, hass_client, entry)
    assert diag["entry"]["data"]["lat"] == "**REDACTED**"
    assert diag["settings"]["lat"] == 47.5
    assert diag["settings"]["day_start"] == "maghrib"
    assert set(diag["prayer_times"]) == {"fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha"}
    assert diag["versions"]["adhanpy"]
