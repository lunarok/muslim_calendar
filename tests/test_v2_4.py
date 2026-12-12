"""Version 2.4: calculation methods, high latitudes, month starts, makruh sensor removed."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.muslim_calendar import calculations as calc
from custom_components.muslim_calendar.const import CALC_METHODS, DOMAIN

from .conftest import V2_DATA

KEYS = ("fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha")

# Reference times of 12 December 2026, from Aladhan (api.aladhan.com/v1/timings,
# methods 20, 17, 7, 21, 14, 19, 18, 15), an independent implementation.
# Asr may differ by a minute or two: Aladhan's Asr is a little later than
# adhanpy's, which matches a NOAA solar position within a minute.
REFERENCES = [
    ("kemenag", -6.2, 106.8167, "Asia/Jakarta", "04:07 05:32 11:46 15:13 18:01 19:17"),
    ("jakim", 3.139, 101.6869, "Asia/Kuala_Lumpur", "05:45 07:08 13:07 16:31 19:05 20:20"),
    ("tehran", 35.6892, 51.389, "Asia/Tehran", "05:35 07:05 11:58 14:34 17:12 18:02"),
    ("morocco", 33.5731, -7.5898, "Africa/Casablanca", "05:51 07:25 12:29 15:05 17:28 18:47"),
    ("russia", 55.7558, 37.6173, "Europe/Moscow", "06:44 08:50 12:23 13:44 15:56 17:54"),
    ("algeria", 36.7538, 3.0588, "Africa/Algiers", "06:18 07:51 12:41 15:14 17:32 18:59"),
    ("tunisia", 36.8065, 10.1815, "Africa/Tunis", "05:50 07:22 12:13 14:46 17:03 18:36"),
]


def _minutes(value: str) -> int:
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def _times(method: str, lat: float, lon: float, tz: str, day: date, **kwargs) -> dict:
    settings = calc.Settings(
        lat=lat, lon=lon, method=method, adjustments={}, iqamah={}, **kwargs
    )
    return calc.day_times(settings, day, ZoneInfo(tz))


@pytest.mark.parametrize(("method", "lat", "lon", "tz", "expected"), REFERENCES)
def test_methods_against_aladhan(method, lat, lon, tz, expected) -> None:
    times = _times(method, lat, lon, tz, date(2026, 12, 12))
    for key, value in zip(KEYS, expected.split(), strict=True):
        gap = _minutes(times[key].strftime("%H:%M")) - _minutes(value)
        assert abs(gap) <= (2 if key == "asr" else 1), (method, key, gap)


def test_moonsighting_committee_london() -> None:
    """Same Fajr, sunrise and Isha as Aladhan; adhanpy adds the committee's
    +5 min to Dhuhr and +3 min to Maghrib."""
    times = _times("moonsighting", 51.5074, -0.1278, "Europe/London", date(2026, 12, 12))
    assert times["fajr"].strftime("%H:%M") == "06:16"
    assert times["shuruq"].strftime("%H:%M") == "07:57"
    assert times["dhuhr"].strftime("%H:%M") == "11:59"
    assert times["isha"].strftime("%H:%M") == "17:28"


@pytest.mark.parametrize("method", CALC_METHODS)
@pytest.mark.parametrize(
    ("lat", "lon", "tz"),
    [
        (47.47, -0.55, "Europe/Paris"),  # Angers
        (21.4225, 39.8262, "Asia/Riyadh"),  # Makkah
        (-6.2, 106.8167, "Asia/Jakarta"),  # Jakarta
        (59.91, 10.75, "Europe/Oslo"),  # Oslo, short nights in June
    ],
)
def test_every_method_gives_ordered_times(method, lat, lon, tz) -> None:
    for day in (date(2026, 6, 21), date(2026, 12, 21)):
        times = _times(method, lat, lon, tz, day, fajr_angle=18.0, isha_angle=17.0)
        values = [times[key] for key in KEYS]
        assert values == sorted(values), (method, day)


def test_london_keeps_its_times() -> None:
    """The former London entry keeps the ISNA angles it always used."""
    day = date(2026, 12, 12)
    london = _times("london", 51.5074, -0.1278, "Europe/London", day)
    isna = _times("isna", 51.5074, -0.1278, "Europe/London", day)
    assert london == isna


def test_high_latitude_rule() -> None:
    """Oslo in June: the seventh of the night bounds Fajr and Isha closer to
    sunrise and sunset than the middle of the night (the previous behaviour)."""
    day = date(2026, 6, 21)
    middle = _times("mwl", 59.91, 10.75, "Europe/Oslo", day)
    seventh = _times(
        "mwl", 59.91, 10.75, "Europe/Oslo", day, high_latitude_rule="seventh_of_the_night"
    )
    angle = _times("mwl", 59.91, 10.75, "Europe/Oslo", day, high_latitude_rule="twilight_angle")
    assert seventh["fajr"] > middle["fajr"]
    assert seventh["isha"] < middle["isha"]
    assert seventh["fajr"] > angle["fajr"] > middle["fajr"]
    # The default is the previous behaviour. It matters even in Angers: with
    # UOIF 12°, the seventh of the night moves Fajr of 21 June by 28 minutes.
    angers = _times("france", 47.47, -0.55, "Europe/Paris", day)
    assert angers == _times(
        "france", 47.47, -0.55, "Europe/Paris", day, high_latitude_rule="middle_of_the_night"
    )
    angers_seventh = _times(
        "france", 47.47, -0.55, "Europe/Paris", day, high_latitude_rule="seventh_of_the_night"
    )
    assert (angers_seventh["fajr"] - angers["fajr"]).total_seconds() == 28 * 60


@pytest.mark.parametrize("day", [date(2026, 6, 21), date(2026, 12, 21)])
def test_polar_day_and_night_use_closest_day(day: date) -> None:
    """Tromsø: no sunset in June, no sunrise in December. The update used to fail."""
    times = _times("mwl", 69.65, 18.96, "Europe/Oslo", day)
    values = [times[key] for key in KEYS]
    assert values == sorted(values)
    assert all(value.date() >= day for value in values)
    assert times["dhuhr"].date() == day


# --------------------------------------------------------------------------
# Start of the months
# --------------------------------------------------------------------------


def test_month_start_correction() -> None:
    """1 Ramadan 1448 is calculated on 8 February 2027; announced on the 9th."""
    assert calc.computed_month_start(1448, 9) == date(2027, 2, 8)
    late = {(1448, 9): date(2027, 2, 9)}
    assert calc.hijri(date(2027, 2, 8), 0, late) == calc.HijriDate(1448, 8, 30)
    assert calc.hijri(date(2027, 2, 9), 0, late) == calc.HijriDate(1448, 9, 1)
    # Shawwal keeps the calculation.
    assert calc.hijri(date(2027, 3, 9), 0, late) == calc.HijriDate(1448, 10, 1)

    early = {(1448, 9): date(2027, 2, 7)}
    assert calc.hijri(date(2027, 2, 7), 0, early) == calc.HijriDate(1448, 9, 1)
    assert calc.hijri(date(2027, 2, 6), 0, early) == calc.HijriDate(1448, 8, 29)

    events = calc.find_events(date(2027, 2, 1), 20, 0, late)
    first = next(ev for ev in events if ev["name"] == "First Day of Ramadan")
    assert first["gregorian"] == "2027-02-09"
    starts = calc.find_month_starts(date(2027, 1, 20), 2, 0, month_starts=late)
    assert [m["gregorian"] for m in starts] == ["2027-02-09", "2027-03-09"]


def test_month_start_wins_over_offset() -> None:
    """A correction is a Gregorian day: the global offset doesn't move it."""
    late = {(1448, 9): date(2027, 2, 9)}
    assert calc.hijri(date(2027, 2, 9), 1, late) == calc.HijriDate(1448, 9, 1)
    assert calc.hijri(date(2027, 2, 9), -1, late) == calc.HijriDate(1448, 9, 1)


def test_parse_month_starts() -> None:
    assert calc.parse_month_starts({"1448-09": "2027-02-09", "bad": "x"}) == {
        (1448, 9): date(2027, 2, 9)
    }
    assert calc.parse_month_starts(None) == {}


NEW = {**V2_DATA, "hijri_day_start": "midnight"}


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_set_month_start_action(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2027, 2, 8, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = MockConfigEntry(domain=DOMAIN, data=NEW, minor_version=4)
    await _setup(hass, entry)
    hijri = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_hijri_date"
    )
    assert hass.states.get(hijri).attributes["hijri_month"] == 9

    await hass.services.async_call(
        DOMAIN,
        "set_month_start",
        {"hijri_year": 1448, "hijri_month": 9, "date": "2027-02-09"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert entry.data["month_starts"] == {"1448-09": "2027-02-09"}
    state = hass.states.get(hijri)
    assert state.attributes["hijri_month"] == 8
    assert state.attributes["hijri_day"] == 30

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            "set_month_start",
            {"config_entry_id": entry.entry_id, "hijri_year": 1447, "hijri_month": 9, "date": "2027-02-09"},
            blocking=True,
        )

    # Empty date: back to the calculation.
    await hass.services.async_call(
        DOMAIN,
        "set_month_start",
        {"config_entry_id": entry.entry_id, "hijri_year": 1448, "hijri_month": 9},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert entry.data["month_starts"] == {}
    assert hass.states.get(hijri).attributes["hijri_month"] == 9


async def test_migration_to_1_4(hass: HomeAssistant, time_zone) -> None:
    """koc becomes kuwait; the 0/1 makruh sensor and its notice are removed."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={**V2_DATA, "method": "koc", "legacy_unique_ids": True, "hijri_day_start": "midnight"},
        options={**V2_DATA, "method": "koc"},
        minor_version=3,
    )
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    old = registry.async_get_or_create(
        "sensor", DOMAIN, "muslim_calendar_makruh_ibadah", config_entry=entry
    )
    ir.async_create_issue(
        hass,
        DOMAIN,
        f"deprecated_makruh_sensor_{entry.entry_id}",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="deprecated_makruh_sensor",
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert (entry.version, entry.minor_version) == (2, 1)
    (location,) = entry.subentries.values()
    assert location.data["method"] == "kuwait"
    assert registry.async_get(old.entity_id) is None
    assert ir.async_get(hass).async_get_issue(
        DOMAIN, f"deprecated_makruh_sensor_{entry.entry_id}"
    ) is None
    assert registry.async_get_entity_id("binary_sensor", DOMAIN, "muslim_calendar_makruh_time")
