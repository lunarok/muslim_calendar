"""Prayer times and calendar, without Home Assistant running."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from custom_components.muslim_calendar import calculations as calc

TZ = ZoneInfo("Europe/Paris")
DAY = date(2026, 12, 1)


def settings(method: str = "france", **kwargs) -> calc.Settings:
    return calc.Settings(
        lat=47.47098,
        lon=-0.636,
        method=method,
        adjustments={},
        iqamah={"fajr": 10, "dhuhr": 10, "asr": 10, "maghrib": 5, "isha": 5},
        **kwargs,
    )


def hhmm(times: dict[str, datetime]) -> dict[str, str]:
    return {key: value.strftime("%H:%M") for key, value in times.items()}


def test_times_of_version_2() -> None:
    """Same times as version 2.0.10 in Angers on 1 December 2026 (UOIF)."""
    assert hhmm(calc.day_times(settings(), DAY, TZ)) == {
        "fajr": "07:16",
        "shuruq": "08:29",
        "dhuhr": "12:52",
        "asr": "14:54",
        "maghrib": "17:14",
        "isha": "18:27",
    }


def test_adjustments() -> None:
    s = settings()
    s.adjustments = {"fajr": 5, "isha": -3}
    times = hhmm(calc.day_times(s, DAY, TZ))
    assert times["fajr"] == "07:21"
    assert times["isha"] == "18:24"
    assert times["shuruq"] == "08:29"


@pytest.mark.parametrize("method", ["turkey", "jafari"])
def test_methods_without_adhan_preset(method: str) -> None:
    """Fajr is well before sunrise (it was AT sunrise before 2.1)."""
    times = calc.day_times(settings(method), DAY, TZ)
    assert (times["shuruq"] - times["fajr"]).total_seconds() > 3600


def test_jafari_maghrib_after_sunset() -> None:
    times = calc.day_times(settings("jafari"), DAY, TZ)
    sunset = calc.day_times(settings("mwl"), DAY, TZ)["maghrib"]
    assert 10 * 60 < (times["maghrib"] - sunset).total_seconds() < 30 * 60


def test_custom_angles() -> None:
    custom = calc.day_times(settings("custom", fajr_angle=12, isha_angle=12), DAY, TZ)
    assert hhmm(custom)["fajr"] == "07:16"


def test_hanafi_asr_is_later() -> None:
    shafi = calc.day_times(settings(), DAY, TZ)["asr"]
    hanafi = calc.day_times(settings(asr_madhab="hanafi"), DAY, TZ)["asr"]
    assert hanafi > shafi


def test_next_prayer_after_isha_is_tomorrow_fajr() -> None:
    s = settings()
    day = calc.compute_day(s, DAY, TZ)
    nxt = calc.next_prayer(day, s, datetime(2026, 12, 1, 20, 0, tzinfo=TZ))
    assert nxt["key"] == "fajr"
    assert nxt["time"].date() == date(2026, 12, 2)
    assert nxt["iqamah"] == nxt["time"].replace(minute=nxt["time"].minute + 10)


def test_next_prayer_counts_minutes() -> None:
    s = settings()
    day = calc.compute_day(s, DAY, TZ)
    nxt = calc.next_prayer(day, s, datetime(2026, 12, 1, 12, 40, tzinfo=TZ))
    assert (nxt["key"], nxt["minutes_until"]) == ("dhuhr", 12)


def test_tahajjud_of_current_night() -> None:
    s = settings()
    day = calc.compute_day(s, DAY, TZ)
    before_fajr = calc.current_tahajjud(day, datetime(2026, 12, 1, 1, 0, tzinfo=TZ))
    evening = calc.current_tahajjud(day, datetime(2026, 12, 1, 20, 0, tzinfo=TZ))
    assert before_fajr.date() == date(2026, 12, 1)
    assert evening.date() == date(2026, 12, 2)


def test_makruh_slots() -> None:
    s = settings()
    day = calc.compute_day(s, DAY, TZ)
    slots = calc.forbidden_slots(day, s)
    assert calc.in_forbidden_slot(slots, datetime(2026, 12, 1, 8, 35, tzinfo=TZ))
    assert calc.in_forbidden_slot(slots, datetime(2026, 12, 1, 12, 45, tzinfo=TZ))
    assert not calc.in_forbidden_slot(slots, datetime(2026, 12, 1, 14, 0, tzinfo=TZ))


def test_hijri_and_offset() -> None:
    assert calc.hijri_info(DAY)["date_full"] == "21 Jumada al-Akhir 1448"
    assert calc.hijri_info(DAY, -1)["day"] == 20


def test_events_have_no_duplicate_day() -> None:
    events = calc.find_events(DAY)
    keys = [(ev["gregorian"], ev["name"]) for ev in events]
    assert len(keys) == len(set(keys))
    assert events[0]["name"] == "Al-Isra wal-Miraj"


def test_month_starts() -> None:
    starts = calc.find_month_starts(DAY)
    assert len(starts) == 12
    assert starts[0]["month_name"] == "Rajab"


def test_qibla() -> None:
    direction = calc.qibla_direction(47.47098, -0.636)
    assert round(direction, 1) == 114.5
    assert calc.cardinal(direction) == "ESE"


# --------------------------------------------------------------------------
# 2.3: Hijri day at Maghrib, nights, calendar on demand, Imsak, makruh
# --------------------------------------------------------------------------


def test_hijri_day_changes_at_maghrib() -> None:
    """Angers, 1 December 2026: Maghrib at 17:14 (UOIF). 21 -> 22 Jumada al-Akhir."""
    s = settings(day_start="maghrib")
    day = calc.compute_day(s, DAY, TZ)
    before = datetime(2026, 12, 1, 17, 13, tzinfo=TZ)
    after = datetime(2026, 12, 1, 17, 14, tzinfo=TZ)
    night = datetime(2026, 12, 2, 1, 0, tzinfo=TZ)
    assert calc.hijri_info(calc.hijri_day_of(day, s, before))["day"] == 21
    assert calc.hijri_info(calc.hijri_day_of(day, s, after))["day"] == 22
    # After midnight, the next day is computed: still 22.
    day2 = calc.compute_day(s, date(2026, 12, 2), TZ)
    assert calc.hijri_info(calc.hijri_day_of(day2, s, night))["day"] == 22


def test_hijri_day_at_midnight_as_before() -> None:
    s = settings(day_start="midnight")
    day = calc.compute_day(s, DAY, TZ)
    evening = datetime(2026, 12, 1, 21, 0, tzinfo=TZ)
    assert calc.hijri_day_of(day, s, evening) == DAY


def test_laylat_al_qadr_starts_the_evening_before() -> None:
    """27 Ramadan 1448 (Umm al-Qura) is Saturday 6 March 2027: the night is
    from Maghrib on Friday 5 March to Fajr on the 6th."""
    s = settings(day_start="maghrib")
    events = calc.with_spans(calc.find_events(date(2027, 3, 1), 10), s, TZ)
    qadr = next(ev for ev in events if ev["name"] == "Laylat al-Qadr")
    assert qadr["night"] and not qadr["all_day"]
    assert qadr["start"] == calc.day_times(s, date(2027, 3, 5), TZ)["maghrib"]
    assert qadr["end"] == calc.day_times(s, date(2027, 3, 6), TZ)["fajr"]
    # Days stay all day: Eid al-Fitr on 9 March 2027.
    eid = next(ev for ev in events if ev["name"] == "Eid al-Fitr")
    assert eid["all_day"] and eid["start"].date() == date(2027, 3, 9)


def test_nights_all_day_at_midnight() -> None:
    s = settings(day_start="midnight")
    events = calc.with_spans(calc.find_events(date(2027, 3, 1), 10), s, TZ)
    qadr = next(ev for ev in events if ev["name"] == "Laylat al-Qadr")
    assert qadr["all_day"] and qadr["start"].date() == date(2027, 3, 6)


def test_calendar_items_past_and_far_future() -> None:
    """Any range: past years and beyond the 400 days computed for the sensors."""
    s = settings(day_start="maghrib")
    events, months = calc.calendar_items(s, date(2020, 1, 1), date(2020, 12, 31), TZ)
    assert {ev["name"] for ev in events} >= {"Eid al-Fitr", "Eid al-Adha", "Laylat al-Qadr"}
    assert len(months) == 12
    events, months = calc.calendar_items(s, date(2030, 1, 1), date(2030, 1, 31), TZ)
    assert months and months[0]["gregorian"].startswith("2030-01")
    # Outside the Umm al-Qura table: nothing, and no error.
    assert calc.calendar_items(s, date(2090, 1, 1), date(2090, 1, 31), TZ) == ([], [])


def test_calendar_items_include_a_night_starting_the_day_before_the_range() -> None:
    """A range starting on 6 March 2027 still shows the night of the 5th-6th."""
    s = settings(day_start="maghrib")
    events, _ = calc.calendar_items(s, date(2027, 3, 6), date(2027, 3, 6), TZ)
    assert "Laylat al-Qadr" in {ev["name"] for ev in events}


def test_imsak_minutes() -> None:
    fajr = datetime(2026, 12, 1, 7, 16, tzinfo=TZ)
    assert calc.imsak(fajr).strftime("%H:%M") == "07:06"
    assert calc.imsak(fajr, 0) == fajr
    assert calc.imsak(fajr, 20).strftime("%H:%M") == "06:56"


def test_current_makruh_slot() -> None:
    s = settings()
    slots = calc.forbidden_slots(calc.compute_day(s, DAY, TZ), s)
    assert calc.current_slot(slots, datetime(2026, 12, 1, 8, 35, tzinfo=TZ)) == "tulu"
    assert calc.current_slot(slots, datetime(2026, 12, 1, 12, 45, tzinfo=TZ)) == "istiwa"
    assert calc.current_slot(slots, datetime(2026, 12, 1, 17, 0, tzinfo=TZ)) == "ghurub"
    assert calc.current_slot(slots, datetime(2026, 12, 1, 10, 0, tzinfo=TZ)) is None


# Reference places, 1 December 2026. Regression values of adhanpy: they lock
# the times so that a change of method or library shows up in CI. Cross-check
# them against an official timetable before changing them.
@pytest.mark.parametrize(
    ("lat", "lon", "method", "tz", "expected"),
    [
        (  # Makkah, Umm al-Qura: Isha 90 min after Maghrib
            21.4225, 39.8262, "makkah", "Asia/Riyadh",
            {"fajr": "05:21", "shuruq": "06:42", "dhuhr": "12:10", "asr": "15:16", "maghrib": "17:37", "isha": "19:07"},
        ),
        (  # Jakarta, 20° / 18° (as Kemenag, without its 2-minute ihtiyat)
            -6.2, 106.8167, "singapore", "Asia/Jakarta",
            {"fajr": "04:04", "shuruq": "05:28", "dhuhr": "11:43", "asr": "15:07", "maghrib": "17:55", "isha": "19:11"},
        ),
    ],
)
def test_reference_places(lat, lon, method, tz, expected) -> None:
    s = calc.Settings(lat=lat, lon=lon, method=method, adjustments={}, iqamah={})
    assert hhmm(calc.day_times(s, DAY, ZoneInfo(tz))) == expected


# A published mosque timetable (Mawaqit, 2026) near Angers, 47.46° N 0.52° W:
# Fajr, Shuruq, Dhuhr, Maghrib, Isha on the 15th of each month. The mosque
# uses UOIF 12° with fixed offsets (Fajr −5, Dhuhr +5, Maghrib +4, Isha +5):
# with the same offsets the times agree within a minute all year round.
# Asr is left out: the timetable is 1 to 5 minutes later depending on the
# season, a difference of method that the offsets cannot reproduce.
MOSQUE_NEAR_ANGERS = [
    (1, ("07:27", "08:45", "13:16", "17:42", "18:56")),
    (2, ("06:55", "08:08", "13:21", "18:29", "19:38")),
    (3, ("06:04", "07:15", "13:16", "19:11", "20:19")),
    (4, ("05:57", "07:14", "14:07", "20:55", "22:08")),
    (5, ("04:57", "06:25", "14:03", "21:36", "23:01")),
    (6, ("04:23", "06:04", "14:08", "22:05", "23:42")),
    (7, ("04:45", "06:20", "14:13", "21:59", "23:30")),
    (8, ("05:37", "06:58", "14:12", "21:18", "22:35")),
    (9, ("06:27", "07:39", "14:02", "20:18", "21:27")),
    (10, ("07:09", "08:20", "13:53", "19:18", "20:26")),
    (11, ("06:51", "08:07", "12:52", "17:30", "18:42")),
    (12, ("07:23", "08:43", "13:02", "17:15", "18:31")),
]


@pytest.mark.parametrize(("month", "expected"), MOSQUE_NEAR_ANGERS)
def test_mosque_timetable_near_angers(month: int, expected: tuple[str, ...]) -> None:
    s = calc.Settings(
        lat=47.46,
        lon=-0.52,
        method="france",
        adjustments={"fajr": -5, "dhuhr": 5, "maghrib": 4, "isha": 5},
        iqamah={},
    )
    times = calc.day_times(s, date(2026, month, 15), TZ)
    for key, value in zip(("fajr", "shuruq", "dhuhr", "maghrib", "isha"), expected, strict=True):
        h, m = map(int, value.split(":"))
        reference = times[key].replace(hour=h, minute=m)
        assert abs((times[key] - reference).total_seconds()) <= 60, (month, key)
