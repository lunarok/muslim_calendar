"""Version 2.5: locations as subentries, prayer events, actions get_times and
get_hijri, additional events, fasting, Ramadan, sacred nights and Jumu'a.

Dates are those of the Umm al-Qura calendar (hijridate): 1 Ramadan 1448 is
8 February 2027, 27 Ramadan (Laylat al-Qadr) 6 March 2027, Eid al-Adha
16 May 2027, Ashura 1449 15 June 2027.
"""

from __future__ import annotations

from datetime import date, datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
)

from custom_components.muslim_calendar import calculations as calc
from custom_components.muslim_calendar.const import DOMAIN, EVENT_PRAYER

from .conftest import V2_DATA

# A location of Angers (UOIF), as stored by the form of 2.5.
LOCATION = {k: v for k, v in V2_DATA.items()}
SHARED = {"names_language": "en", "hijri_day_start": "maghrib", "hijri_offset": 0}


def _entry(hass: HomeAssistant, *locations: tuple[str, dict], options=None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Muslim Calendar",
        version=2,
        minor_version=1,
        options=SHARED if options is None else options,
        subentries_data=[
            ConfigSubentryData(data=data, subentry_type="location", title=title, unique_id=None)
            for title, data in locations
        ],
    )
    entry.add_to_hass(hass)
    return entry


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _sub(entry: MockConfigEntry, title: str) -> str:
    return next(s.subentry_id for s in entry.subentries.values() if s.title == title)


def _state(hass: HomeAssistant, domain: str, unique_id: str):
    entity_id = er.async_get(hass).async_get_entity_id(domain, DOMAIN, unique_id)
    assert entity_id, unique_id
    return hass.states.get(entity_id)


# ---------------------------------------------------------------- calculations


def test_additional_events() -> None:
    events = calc.find_events(
        date(2027, 5, 1), 60, extra=["tasua", "tarwiyah", "tashriq"]
    )
    by_name: dict[str, list[str]] = {}
    for ev in events:
        by_name.setdefault(ev["name"], []).append(ev["gregorian"])
    assert by_name["Day of Tarwiyah"] == ["2027-05-14"]
    assert by_name["Days of Tashriq"] == ["2027-05-17", "2027-05-18", "2027-05-19"]
    assert by_name["Tasua"] == ["2027-06-14"]
    assert "White Days" not in by_name
    # Off by default: nothing more than in 2.4.
    plain = {ev["name"] for ev in calc.find_events(date(2027, 5, 1), 60)}
    assert plain.isdisjoint({"Day of Tarwiyah", "Days of Tashriq", "Tasua"})


def test_weekly_monthly_and_odd_nights() -> None:
    events = calc.find_events(
        date(2027, 2, 26), 14, extra=["white_days", "monday_thursday", "odd_nights"]
    )
    names = {(ev["name"], ev["gregorian"]) for ev in events}
    assert ("Monday Fast", "2027-03-01") in names
    assert ("Thursday Fast", "2027-03-04") in names
    # 21 Ramadan 1448 is 28 February 2027: a night, from the evening before.
    odd = [ev for ev in events if ev["name"] == "Odd Night"]
    assert [ev["gregorian"] for ev in odd] == [
        "2027-02-28", "2027-03-02", "2027-03-04", "2027-03-08",
    ]
    assert all(ev["night"] for ev in odd)
    # 27 is Laylat al-Qadr, not an odd night.
    assert ("Odd Night", "2027-03-06") not in names
    # 13-15 Sha'ban 1448.
    white = calc.find_events(date(2027, 1, 1), 31, extra=["white_days"])
    assert [ev["gregorian"] for ev in white if ev["name"] == "White Days"] == [
        "2027-01-21", "2027-01-22", "2027-01-23",
    ]


@pytest.mark.parametrize(
    ("day", "recommended", "reasons", "forbidden"),
    [
        (date(2027, 2, 8), False, [], None),  # 1 Ramadan, a Monday: obligatory
        (date(2027, 3, 11), True, ["thursday", "six_shawwal"], None),
        (date(2027, 5, 15), True, ["arafat"], None),  # 9 Dhu al-Hijjah, Saturday
        (date(2027, 5, 16), False, [], "eid_al_adha"),
        (date(2027, 5, 17), False, [], "tashriq"),  # a Monday, but Tashriq
        (date(2027, 6, 15), True, ["ashura"], None),
        (date(2027, 1, 23), True, ["white_days"], None),  # 15 Sha'ban, Saturday
    ],
)
def test_fasting(day: date, recommended: bool, reasons: list[str], forbidden: str | None) -> None:
    fast = calc.fasting(day)
    assert fast["recommended"] is recommended
    assert fast["reasons"] == reasons
    assert fast["forbidden_reason"] == forbidden


def test_next_fridays() -> None:
    assert calc.next_fridays(date(2026, 12, 1)) == [date(2026, 12, 4), date(2026, 12, 11)]
    assert calc.next_fridays(date(2026, 12, 4))[0] == date(2026, 12, 4)


# ---------------------------------------------------------------- entities


async def test_two_locations(hass: HomeAssistant, time_zone) -> None:
    """Each location has its device, named after it, and its entities."""
    hass.states.async_set("person.me", "away", {"latitude": 21.42, "longitude": 39.83})
    entry = _entry(
        hass,
        ("Home", LOCATION),
        ("Me", {**LOCATION, "location": "person.me", "method": "makkah"}),
    )
    await _setup(hass, entry)
    home, me = _sub(entry, "Home"), _sub(entry, "Me")
    devices = dr.async_get(hass)
    assert devices.async_get_device(identifiers={(DOMAIN, home)}).name == "Home"
    assert devices.async_get_device(identifiers={(DOMAIN, me)}).name == "Me"
    registry = er.async_get(hass)
    fajr = registry.async_get_entity_id("sensor", DOMAIN, f"{me}_prayer_0_prayer_times_fajr")
    assert fajr == "sensor.me_fajr"
    assert registry.async_get(fajr).config_subentry_id == me
    qibla = float(_state(hass, "sensor", f"{me}_qibla_direction").state)
    assert float(_state(hass, "sensor", f"{home}_qibla_direction").state) != qibla


async def test_shared_settings_apply_to_every_location(hass: HomeAssistant, time_zone) -> None:
    entry = _entry(
        hass,
        ("Home", LOCATION),
        ("Office", {**LOCATION, "lat": 48.85, "lon": 2.35}),
        options={**SHARED, "names_language": "fr"},
    )
    await _setup(hass, entry)
    for title in ("Home", "Office"):
        state = _state(hass, "sensor", f"{_sub(entry, title)}_hijri_month")
        assert state is not None
        hijri = _state(hass, "sensor", f"{_sub(entry, title)}_hijri_date")
        assert hijri.state.endswith(" H")


async def test_prayer_events(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Dhuhr in Angers on 1 December 2026 is at 12:52: the adhan fires on the
    bus and on the event entity, the iqamah ten minutes later."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 51, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    events = async_capture_events(hass, EVENT_PRAYER)

    freezer.move_to(datetime(2026, 12, 1, 12, 52, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(events) == 1
    data = events[0].data
    assert (data["prayer"], data["kind"], data["location"]) == ("dhuhr", "adhan", "Home")
    assert data["subentry_id"] == home
    assert data["device_id"]
    assert dt_util.parse_datetime(data["time"]) == datetime(2026, 12, 1, 12, 52, tzinfo=tz)
    adhan = _state(hass, "event", f"{home}_adhan_event")
    assert adhan.attributes["event_type"] == "dhuhr"
    assert _state(hass, "event", f"{home}_iqamah_event").state == "unknown"

    freezer.move_to(datetime(2026, 12, 1, 13, 2, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [(e.data["prayer"], e.data["kind"]) for e in events] == [
        ("dhuhr", "adhan"),
        ("dhuhr", "iqamah"),
    ]
    assert _state(hass, "event", f"{home}_iqamah_event").attributes["event_type"] == "dhuhr"


async def test_nothing_fires_for_what_passed_before_start(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 53, 30, tzinfo=tz))
    events = async_capture_events(hass, EVENT_PRAYER)
    await _setup(hass, _entry(hass, ("Home", LOCATION)))
    freezer.move_to(datetime(2026, 12, 1, 12, 54, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert events == []


async def test_jumua(hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory) -> None:
    """Tuesday 1 December 2026: the next Jumu'a is Friday 4 at the time of the
    mosque; on Friday it fires with the adhans."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", {**LOCATION, "jumua_time": "13:30"}))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    jumua = _state(hass, "sensor", f"{home}_jumua")
    assert dt_util.parse_datetime(jumua.state) == datetime(2026, 12, 4, 13, 30, tzinfo=tz)

    freezer.move_to(datetime(2026, 12, 4, 13, 29, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    events = async_capture_events(hass, EVENT_PRAYER)
    freezer.move_to(datetime(2026, 12, 4, 13, 30, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [(e.data["prayer"], e.data["kind"]) for e in events] == [("jumua", "adhan")]
    assert _state(hass, "event", f"{home}_adhan_event").attributes["event_type"] == "jumua"


async def test_jumua_defaults_to_dhuhr(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 4, 15, 0, tzinfo=tz))  # Friday, after Jumu'a
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    jumua = dt_util.parse_datetime(_state(hass, "sensor", f"{_sub(entry, 'Home')}_jumua").state)
    # Still the Jumu'a of today during an hour, then the next Friday.
    assert jumua.date() == date(2026, 12, 11)
    assert jumua.astimezone(tz).strftime("%H:%M") == "12:56"


async def test_ramadan_and_iftar(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2027, 3, 1, 12, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    ramadan = _state(hass, "binary_sensor", f"{home}_ramadan")
    assert ramadan.state == "on"
    assert ramadan.attributes["day"] == 22
    assert ramadan.attributes["last_ten_nights"] is True
    iftar = _state(hass, "sensor", f"{home}_ramadan_iftar")
    maghrib = dt_util.parse_datetime(iftar.attributes["time"])
    assert maghrib.date() == date(2027, 3, 1)
    assert int(iftar.state) == round((maghrib - dt_util.now()).total_seconds() / 60)
    imsak = _state(hass, "sensor", f"{home}_ramadan_imsak")
    assert dt_util.parse_datetime(imsak.attributes["time"]).date() == date(2027, 3, 2)
    assert _state(hass, "binary_sensor", f"{home}_fasting_recommended").state == "off"


async def test_ramadan_starts_at_maghrib_of_the_eve(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """7 February 2027: Ramadan starts at Maghrib (first Tarawih); the next
    imsak is the one of the first fast."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2027, 2, 7, 12, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    assert _state(hass, "binary_sensor", f"{home}_ramadan").state == "off"
    assert _state(hass, "binary_sensor", f"{home}_ramadan").attributes["fasting_tomorrow"] is True
    iftar = _state(hass, "sensor", f"{home}_ramadan_iftar")
    assert iftar.attributes["ramadan"] is False
    imsak = _state(hass, "sensor", f"{home}_ramadan_imsak")
    assert imsak.attributes["date"] == "2027-02-08"
    assert imsak.attributes["ramadan"] is True
    freezer.move_to(datetime(2027, 2, 7, 20, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert _state(hass, "binary_sensor", f"{home}_ramadan").state == "on"


async def test_countdowns_every_day(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Outside Ramadan too (Sunnah fasts, days made up): after Maghrib the next
    iftar is tomorrow's."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 18, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    iftar = _state(hass, "sensor", f"{home}_ramadan_iftar")
    assert dt_util.parse_datetime(iftar.attributes["time"]).date() == date(2026, 12, 2)
    assert iftar.attributes["ramadan"] is False
    assert int(iftar.state) > 0
    imsak = _state(hass, "sensor", f"{home}_ramadan_imsak")
    assert imsak.attributes["date"] == "2026-12-02"
    assert _state(hass, "binary_sensor", f"{home}_ramadan").state == "off"


async def test_fasting_forbidden(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Eid al-Adha 1448 is 16 May 2027, then three days of Tashriq."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2027, 5, 15, 12, 0, tzinfo=tz))  # Saturday, Arafat
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    forbidden = _state(hass, "binary_sensor", f"{home}_fasting_forbidden")
    assert forbidden.state == "off"
    assert forbidden.attributes["tomorrow"] is True
    assert forbidden.attributes["tomorrow_reason"] == "eid_al_adha"
    assert forbidden.attributes["next_date"] == "2027-05-16"
    assert [d["date"] for d in forbidden.attributes["upcoming"][:4]] == [
        "2027-05-16", "2027-05-17", "2027-05-18", "2027-05-19",
    ]
    assert forbidden.attributes["upcoming"][1]["reason"] == "tashriq"

    freezer.move_to(datetime(2027, 5, 16, 12, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    forbidden = _state(hass, "binary_sensor", f"{home}_fasting_forbidden")
    assert forbidden.state == "on"
    assert forbidden.attributes["reason"] == "eid_al_adha"
    assert forbidden.attributes["kind"] == "haram"
    assert forbidden.attributes["next_date"] == "2027-05-17"


async def test_friday_alone_is_makruh(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 4, 12, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    forbidden = _state(hass, "binary_sensor", f"{_sub(entry, 'Home')}_fasting_forbidden")
    assert forbidden.state == "on"
    assert (forbidden.attributes["reason"], forbidden.attributes["kind"]) == (
        "friday_alone", "makruh",
    )


async def test_disliked_fasts_can_be_turned_off(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 4, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = _entry(hass, ("Home", LOCATION), options={**SHARED, "makruh_fasts": False})
    await _setup(hass, entry)
    forbidden = _state(hass, "binary_sensor", f"{_sub(entry, 'Home')}_fasting_forbidden")
    assert forbidden.state == "off"
    assert all(d["kind"] == "haram" for d in forbidden.attributes["upcoming"])


def test_forbidden_days_of_a_year() -> None:
    days = calc.forbidden_days(date(2027, 1, 1), 365, makruh=False)
    assert {d["reason"] for d in days} == {"eid_al_fitr", "eid_al_adha", "tashriq"}
    assert len(days) == 5
    assert days[0] == {"date": "2027-03-09", "reason": "eid_al_fitr", "kind": "haram"}


def test_disliked_fasts() -> None:
    """Friday 4 December 2026 alone is makruh; Friday 22 January 2027 is
    14 Sha'ban (a white day), so it is a Sunnah fast. Option off: nothing."""
    assert calc.fasting(date(2026, 12, 4))["disliked_reason"] == "friday_alone"
    assert calc.fasting(date(2026, 12, 5))["disliked_reason"] == "saturday_alone"
    assert calc.fasting(date(2027, 1, 22))["disliked"] is False
    assert calc.fasting(date(2026, 12, 4), makruh=False)["disliked"] is False
    assert calc.fasting(date(2026, 12, 1))["disliked"] is False
    # The day of doubt, when Sha'ban has 30 days in the calculation.
    doubt = [d for d in calc.forbidden_days(date(2026, 1, 1), 800) if d["kind"] == "makruh"]
    assert doubt and all(d["reason"] == "day_of_doubt" for d in doubt)
    day = date.fromisoformat(doubt[0]["date"])
    assert calc.hijri(day).month == 8 and calc.hijri(day).day == 30


async def test_sacred_night(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Laylat al-Qadr 1448: from Maghrib of 5 March 2027 to Fajr of the 6th,
    even when the Hijri day starts at midnight."""
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2027, 3, 5, 15, 0, tzinfo=tz))
    entry = _entry(hass, ("Home", LOCATION), options={"hijri_day_start": "midnight"})
    await _setup(hass, entry)
    home = _sub(entry, "Home")
    night = _state(hass, "binary_sensor", f"{home}_sacred_night")
    # The last ten nights: the night of the 26th ended at Fajr.
    assert night.state == "off"
    freezer.move_to(datetime(2027, 3, 5, 22, 0, tzinfo=tz))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    night = _state(hass, "binary_sensor", f"{home}_sacred_night")
    assert night.state == "on"
    assert night.attributes["name"] == "Laylat al-Qadr"
    assert dt_util.parse_datetime(night.attributes["end"]).date() == date(2027, 3, 6)


async def test_fasting_recommended_sensor(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2027, 6, 14, 12, 0, tzinfo=dt_util.get_default_time_zone()))
    entry = _entry(hass, ("Home", LOCATION))
    await _setup(hass, entry)
    fast = _state(hass, "binary_sensor", f"{_sub(entry, 'Home')}_fasting_recommended")
    assert fast.state == "on"
    assert fast.attributes["reasons"] == ["monday", "tasua"]
    assert fast.attributes["tomorrow"] is True
    assert fast.attributes["tomorrow_reasons"] == ["ashura"]


async def test_extra_events_in_the_calendar(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 12, 0, tzinfo=tz))
    entry = _entry(
        hass, ("Home", LOCATION), options={**SHARED, "extra_events": ["white_days"]}
    )
    await _setup(hass, entry)
    calendar = er.async_get(hass).async_get_entity_id(
        "calendar", DOMAIN, f"{_sub(entry, 'Home')}_calendar"
    )
    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": calendar,
            "start_date_time": datetime(2027, 1, 20, tzinfo=tz),
            "end_date_time": datetime(2027, 1, 25, tzinfo=tz),
        },
        blocking=True,
        return_response=True,
    )
    summaries = [ev["summary"] for ev in result[calendar]["events"]]
    assert summaries.count("White Days") == 3


# ---------------------------------------------------------------- actions


async def test_get_times(hass: HomeAssistant, time_zone) -> None:
    entry = _entry(hass, ("Home", LOCATION), ("Office", {**LOCATION, "lat": 48.85, "lon": 2.35}))
    await _setup(hass, entry)
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, _sub(entry, "Home"))})
    response = await hass.services.async_call(
        DOMAIN,
        "get_times",
        {"device_id": device.id, "date": "2026-12-04", "days": 3},
        blocking=True,
        return_response=True,
    )
    (home,) = response["locations"]
    assert home["name"] == "Home"
    assert home["method"] == "france"
    days = home["days"]
    assert [d["date"] for d in days] == ["2026-12-04", "2026-12-05", "2026-12-06"]
    friday = days[0]
    assert friday["weekday"] == "friday"
    assert friday["hijri"] == "24-06-1448"
    assert friday["dhuhr"] == friday["jumua"] == "12:53"
    assert friday["iqamah"]["dhuhr"] == "13:03"
    assert "jumua" not in days[1]

    everything = await hass.services.async_call(
        DOMAIN, "get_times", {}, blocking=True, return_response=True
    )
    assert [loc["name"] for loc in everything["locations"]] == ["Home", "Office"]


async def test_get_hijri(hass: HomeAssistant, time_zone) -> None:
    entry = _entry(hass, ("Home", LOCATION), options={**SHARED, "names_language": "fr"})
    await _setup(hass, entry)
    response = await hass.services.async_call(
        DOMAIN, "get_hijri", {"date": "2027-05-15"}, blocking=True, return_response=True
    )
    assert response["hijri"] == "09-12-1448"
    assert response["month_key"] == "dhu_al_hijjah"
    assert response["date_local"] == "9 Dhou al-Hijja 1448 H"
    names = [ev["name"] for ev in response["events"]]
    assert "Day of Arafat" in names
    assert response["fasting_recommended"] is True
    assert response["fasting_reasons"] == ["arafat"]
