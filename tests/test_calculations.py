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
