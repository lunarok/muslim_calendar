"""Prayer times, Hijri dates, events and Qibla: pure functions, no Home Assistant.

Every time is an aware ``datetime`` in the time zone of Home Assistant, so
that sensors, the next prayer and the makruh slots work across midnight.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import hijridate
from adhanpy.astronomy.SolarTime import SolarTime
from adhanpy.calculation.CalculationMethod import CalculationMethod
from adhanpy.calculation.CalculationParameters import CalculationParameters
from adhanpy.calculation.HighLatitudeRule import HighLatitudeRule
from adhanpy.calculation.Madhab import Madhab
from adhanpy.calculation.PrayerAdjustments import PrayerAdjustments
from adhanpy.PrayerTimes import PrayerTimes
from adhanpy.util.DateComponents import DateComponents
from adhanpy.util.TimeComponents import TimeComponents

from .const import (
    DAY_START_MAGHRIB,
    DAY_START_MIDNIGHT,
    DEFAULT_HIGH_LATITUDE_RULE,
    DEFAULT_IMSAK,
    EXTRA_DAY_EVENTS,
    EXTRA_MONDAY_THURSDAY,
    HIGH_LAT_ANGLE,
    HIGH_LAT_SEVENTH,
    HIJRI_MONTH_KEYS,
    HIJRI_MONTHS_EN,
    ISLAMIC_EVENTS,
    ISLAMIC_PERIODS,
    MADHAB_HANAFI,
    METHOD_CUSTOM,
    NIGHT_EVENTS,
    PRAYERS,
    WEEKDAY_EVENTS,
)

KAABA = (21.4225, 39.8262)

# Methods adhanpy knows by name.
_ADHAN_METHODS = {
    "isna": CalculationMethod.NORTH_AMERICA,
    "moonsighting": CalculationMethod.MOON_SIGHTING_COMMITTEE,
    "mwl": CalculationMethod.MUSLIM_WORLD_LEAGUE,
    "makkah": CalculationMethod.UMM_AL_QURA,
    "egypt": CalculationMethod.EGYPTIAN,
    "karachi": CalculationMethod.KARACHI,
    "koc": CalculationMethod.KUWAIT,  # migrated to "kuwait" in 1.4
    "kuwait": CalculationMethod.KUWAIT,
    "qatar": CalculationMethod.QATAR,
    "singapore": CalculationMethod.SINGAPORE,
    "france": CalculationMethod.UOIF,
    # The London Unified Mosque Board publishes a timetable, not angles:
    # kept on the method used so far so that existing times don't move.
    "london": CalculationMethod.NORTH_AMERICA,
    "dubai": CalculationMethod.DUBAI,
}

# Methods adhanpy doesn't have: (fajr angle, isha angle, adjustments, maghrib angle).
# Angles as published by the bodies and used by Aladhan (api.aladhan.com/v1/methods).
# Official timetables of some countries add a few minutes of precaution
# (ihtiyat): they are left to the adjustments of each prayer.
_ANGLE_METHODS: dict[str, tuple[float, float, dict[str, int], float | None]] = {
    # Diyanet, Turkey
    "turkey": (18.0, 17.0, {"sunrise": -7, "dhuhr": 5, "asr": 4, "maghrib": 7}, None),
    # Shia Ithna Ashari, Leva Institute, Qum
    "jafari": (16.0, 14.0, {}, 4.0),
    # Institute of Geophysics, University of Tehran
    "tehran": (17.7, 14.0, {}, 4.5),
    # JAKIM, Malaysia
    "jakim": (20.0, 18.0, {}, None),
    # Kementerian Agama, Indonesia
    "kemenag": (20.0, 18.0, {}, None),
    # France: 15° and 18°, used by mosques that don't follow UOIF 12°
    "france_15": (15.0, 15.0, {}, None),
    "france_18": (18.0, 18.0, {}, None),
    "algeria": (18.0, 17.0, {}, None),
    "tunisia": (18.0, 18.0, {}, None),
    # Morocco: the Habous timetables add 5 minutes to Dhuhr and Maghrib
    "morocco": (19.0, 17.0, {"dhuhr": 5, "maghrib": 5}, None),
    # Spiritual Administration of Muslims of Russia
    "russia": (16.0, 15.0, {}, None),
}

_HIGH_LATITUDE_RULES = {
    HIGH_LAT_SEVENTH: HighLatitudeRule.SEVENTH_OF_THE_NIGHT,
    HIGH_LAT_ANGLE: HighLatitudeRule.TWILIGHT_ANGLE,
}

# In the polar circles the sun may not rise or set: the times of the
# closest day where they exist are used (``aqrab al-ayyam``).
MAX_POLAR_SEARCH = 190


@dataclass(slots=True)
class Settings:
    """What the calculation needs, read from the config entry."""

    lat: float
    lon: float
    method: str
    adjustments: dict[str, int]
    iqamah: dict[str, int]
    fajr_angle: float | None = None
    isha_angle: float | None = None
    asr_madhab: str = "shafi"
    hijri_offset: int = 0
    tulu: int = 20
    istiwa: int = 10
    ghurub: int = 15
    imsak: int = DEFAULT_IMSAK
    day_start: str = DAY_START_MIDNIGHT
    high_latitude_rule: str = DEFAULT_HIGH_LATITUDE_RULE
    # (Hijri year, month) -> first Gregorian day, set after the crescent was seen.
    month_starts: dict[tuple[int, int], date] = field(default_factory=dict)
    # Additional events enabled in the shared options (const.EXTRA_EVENTS).
    extra_events: frozenset[str] = frozenset()
    # Time of the Jumu'a set by the mosque, or None for the time of Dhuhr.
    jumua_time: time | None = None
    # Count the disliked fasts (day of doubt, Friday or Saturday alone).
    makruh_fasts: bool = True


def _parameters(settings: Settings) -> tuple[CalculationParameters, float | None]:
    """Return adhanpy parameters and the Maghrib angle, if not sunset."""
    maghrib_angle = None
    if settings.method == METHOD_CUSTOM and None not in (
        settings.fajr_angle,
        settings.isha_angle,
    ):
        params = CalculationParameters(
            fajr_angle=float(settings.fajr_angle), isha_angle=float(settings.isha_angle)
        )
    elif settings.method in _ANGLE_METHODS:
        fajr, isha, adjust, maghrib_angle = _ANGLE_METHODS[settings.method]
        params = CalculationParameters(
            fajr_angle=fajr,
            isha_angle=isha,
            method_adjustments=PrayerAdjustments(**adjust),
        )
    else:
        params = CalculationParameters(
            method=_ADHAN_METHODS.get(settings.method, CalculationMethod.UMM_AL_QURA)
        )
    if settings.asr_madhab == MADHAB_HANAFI:
        params.madhab = Madhab.HANAFI
    if rule := _HIGH_LATITUDE_RULES.get(settings.high_latitude_rule):
        params.high_latitude_rule = rule
    return params, maghrib_angle


def time_zone_at(lat: float, lon: float) -> str | None:
    """IANA time zone of coordinates (2.7.2), offline with tzfpy; None out of
    reach. Blocking: the zone data loads at the first call."""
    import tzfpy  # noqa: PLC0415 - large data, loaded only when needed

    try:
        return tzfpy.get_tz(lon, lat) or None
    except (ValueError, RuntimeError):
        return None


def _floor_minute(value: datetime) -> datetime:
    return value.replace(second=0, microsecond=0)


def day_times(settings: Settings, day: date, tz: ZoneInfo) -> dict[str, datetime]:
    """Return Fajr, Shuruq, Dhuhr, Asr, Maghrib and Isha of a day, adjusted.

    When the sun doesn't rise or set (polar day or night), the clock times
    of the closest day where it does are used.
    """
    try:
        return _day_times(settings, day, tz)
    except (ArithmeticError, RuntimeError, TypeError, ValueError, AttributeError):
        pass
    for distance in range(1, MAX_POLAR_SEARCH):
        for other in (day - timedelta(days=distance), day + timedelta(days=distance)):
            try:
                times = _day_times(settings, other, tz)
            except (ArithmeticError, RuntimeError, TypeError, ValueError, AttributeError):
                continue
            shift = day - other
            return {
                key: datetime.combine(
                    (value.astimezone(tz).date() + shift), value.astimezone(tz).timetz()
                ).replace(tzinfo=tz)
                for key, value in times.items()
            }
    raise ValueError(f"No prayer times near {day} at {settings.lat:.1f}°")


def _day_times(settings: Settings, day: date, tz: ZoneInfo) -> dict[str, datetime]:
    params, maghrib_angle = _parameters(settings)
    pt = PrayerTimes(
        (settings.lat, settings.lon),
        datetime(day.year, day.month, day.day, 12, tzinfo=tz),
        calculation_parameters=params,
        time_zone=tz,
    )
    times = {
        "fajr": pt.fajr,
        "shuruq": pt.sunrise,
        "dhuhr": pt.dhuhr,
        "asr": pt.asr,
        "maghrib": pt.maghrib,
        "isha": pt.isha,
    }
    if maghrib_angle is not None:
        solar = SolarTime(DateComponents(day.year, day.month, day.day), pt.coordinates)
        components = TimeComponents.from_float(solar.hour_angle(-maghrib_angle, True))
        if components is not None:
            maghrib = components.date_components(
                DateComponents(day.year, day.month, day.day)
            ).replace(tzinfo=UTC)
            times["maghrib"] = _floor_minute(maghrib.astimezone(tz))
    values = list(times.values())
    if None in values or values != sorted(values):
        # Near the polar circles the sun may be too low for Asr, or not set.
        raise ValueError("Sun doesn't rise, set or get high enough")
    for prayer in PRAYERS:
        times[prayer] += timedelta(minutes=settings.adjustments.get(prayer, 0))
    return times


def tahajjud(isha: datetime, next_fajr: datetime) -> datetime:
    """Start of the last third of the night between Isha and the next Fajr."""
    return _floor_minute(isha + (next_fajr - isha) * 2 / 3)


@dataclass(slots=True)
class Day:
    """Everything computed once a day (and each hour)."""

    today: date
    yesterday: dict[str, datetime]
    times: dict[str, datetime]
    tomorrow: dict[str, datetime]
    iqamah: dict[str, datetime]


def compute_day(settings: Settings, today: date, tz: ZoneInfo) -> Day:
    """Compute the times of yesterday, today and tomorrow."""
    times = day_times(settings, today, tz)
    return Day(
        today=today,
        yesterday=day_times(settings, today - timedelta(days=1), tz),
        times=times,
        tomorrow=day_times(settings, today + timedelta(days=1), tz),
        iqamah={
            p: times[p] + timedelta(minutes=settings.iqamah.get(p, 10)) for p in PRAYERS
        },
    )


def current_tahajjud(day: Day, now: datetime) -> datetime:
    """Tahajjud of the night we are in, or of the coming night after Fajr."""
    if now < day.times["fajr"]:
        return tahajjud(day.yesterday["isha"], day.times["fajr"])
    return tahajjud(day.times["isha"], day.tomorrow["fajr"])


def next_prayer(day: Day, settings: Settings, now: datetime) -> dict[str, Any]:
    """Return the next of the five prayers, with its time and iqamah."""
    for prayer in PRAYERS:
        if day.times[prayer] > now:
            at = day.times[prayer]
            break
    else:
        prayer, at = "fajr", day.tomorrow["fajr"]
    return {
        "key": prayer,
        "name": prayer.title(),
        "time": at,
        "minutes_until": max(0, math.ceil((at - now).total_seconds() / 60)),
        "iqamah": at + timedelta(minutes=settings.iqamah.get(prayer, 10)),
    }


def forbidden_slots(day: Day, settings: Settings) -> dict[str, datetime]:
    """Return the three makruh slots: after sunrise, before noon, before sunset."""
    times = day.times
    return {
        "tulu_start": times["shuruq"],
        "tulu_end": times["shuruq"] + timedelta(minutes=settings.tulu),
        "istiwa_start": times["dhuhr"] - timedelta(minutes=settings.istiwa),
        "istiwa_end": times["dhuhr"],
        "ghurub_start": times["maghrib"] - timedelta(minutes=settings.ghurub),
        "ghurub_end": times["maghrib"],
    }


def in_forbidden_slot(slots: dict[str, datetime], now: datetime) -> bool:
    """Return True if now is in one of the makruh slots."""
    return any(
        slots[f"{name}_start"] <= now < slots[f"{name}_end"]
        for name in ("tulu", "istiwa", "ghurub")
    )


def imsak(fajr: datetime, minutes: int = DEFAULT_IMSAK) -> datetime:
    """Imsak: a few minutes before Fajr (10 by default, set in the options)."""
    return fajr - timedelta(minutes=minutes)


def current_slot(slots: dict[str, datetime], now: datetime) -> str | None:
    """Name of the makruh slot we are in (tulu, istiwa, ghurub), or None."""
    return next(
        (
            name
            for name in ("tulu", "istiwa", "ghurub")
            if slots[f"{name}_start"] <= now < slots[f"{name}_end"]
        ),
        None,
    )


# --------------------------------------------------------------------------
# Hijri calendar
# --------------------------------------------------------------------------


type MonthStarts = Mapping[tuple[int, int], date]


@dataclass(frozen=True, slots=True)
class HijriDate:
    """A Hijri date. With corrections, a month can have 30 days or more."""

    year: int
    month: int
    day: int


def _previous_month(year: int, month: int) -> tuple[int, int]:
    return (year, month - 1) if month > 1 else (year - 1, 12)


def _next_month(year: int, month: int) -> tuple[int, int]:
    return (year, month + 1) if month < 12 else (year + 1, 1)


def computed_month_start(year: int, month: int, offset: int = 0) -> date:
    """First Gregorian day of a Hijri month, from Umm al-Qura and the offset."""
    start = hijridate.Hijri(year, month, 1).to_gregorian()
    return date(start.year, start.month, start.day) - timedelta(days=offset)


def hijri(day: date, offset: int = 0, month_starts: MonthStarts | None = None) -> HijriDate:
    """Hijri date of a Gregorian day (Umm al-Qura), shifted by ``offset`` days.

    ``month_starts`` holds the months whose first day was announced after the
    crescent was sighted: they start on that day whatever the calculation.
    """
    shifted = day + timedelta(days=offset)
    h = hijridate.Gregorian(shifted.year, shifted.month, shifted.day).to_hijri()
    if not month_starts:
        return HijriDate(h.year, h.month, h.day)
    current = (h.year, h.month)
    best: tuple[tuple[int, int], date] | None = None
    for month in (_previous_month(*current), current, _next_month(*current)):
        start = month_starts.get(month)
        if start is None:
            try:
                start = computed_month_start(*month, offset)
            except (OverflowError, ValueError):
                continue
        if start <= day and (best is None or start > best[1]):
            best = (month, start)
    if best is None:
        return HijriDate(h.year, h.month, h.day)
    (year, month), start = best
    # A month has 30 days at most. If the next month was announced a day
    # later than calculated, the previous one should be corrected too:
    # meanwhile its last day is shown twice rather than as a 31st.
    return HijriDate(year, month, min((day - start).days + 1, 30))


def parse_month_starts(raw: Mapping[str, str] | None) -> dict[tuple[int, int], date]:
    """Read the stored corrections: {"1448-09": "2027-02-08"}."""
    result: dict[tuple[int, int], date] = {}
    for key, value in (raw or {}).items():
        try:
            year, month = (int(part) for part in key.split("-"))
            result[(year, month)] = date.fromisoformat(value)
        except (TypeError, ValueError):
            continue
    return result


def month_start_key(year: int, month: int) -> str:
    """Key of a correction in the stored mapping."""
    return f"{year}-{month:02d}"


def hijri_info(
    day: date, offset: int = 0, month_starts: MonthStarts | None = None
) -> dict[str, Any]:
    """Day, month, year and English month name of the Hijri date."""
    h = hijri(day, offset, month_starts)
    month = HIJRI_MONTHS_EN.get(h.month, "?")
    return {
        "day": h.day,
        "month": h.month,
        "month_key": HIJRI_MONTH_KEYS.get(h.month, ""),
        "month_name": month,
        "year": h.year,
        "date_full": f"{h.day} {month} {h.year}",
    }


def hijri_day_of(day: Day, settings: Settings, now: datetime) -> date:
    """Gregorian day whose Hijri date is the current one.

    With the day starting at Maghrib, the evening already belongs to the
    Hijri date of tomorrow.
    """
    if settings.day_start == DAY_START_MAGHRIB and now >= day.times["maghrib"]:
        return day.today + timedelta(days=1)
    return day.today


def find_events(
    start: date,
    days: int = 400,
    offset: int = 0,
    month_starts: MonthStarts | None = None,
    extra: Iterable[str] = (),
) -> list[dict[str, Any]]:
    """Islamic events from ``start`` on, one entry per day of each event.

    ``night`` is True for the events that are a night: the night before the
    Gregorian day of their Hijri date. ``extra`` lists the additional events
    enabled (``const.EXTRA_EVENTS``).
    """
    extra = frozenset(extra)
    periods = [
        (month, first, last, info)
        for key in sorted(extra)
        for month, first, last, info in EXTRA_DAY_EVENTS.get(key, ())
    ]
    events = []
    for i in range(days):
        day = start + timedelta(days=i)
        try:
            h = hijri(day, offset, month_starts)
        except (OverflowError, ValueError):
            continue
        matches = []
        if (h.month, h.day) in ISLAMIC_EVENTS:
            matches.append(ISLAMIC_EVENTS[(h.month, h.day)])
        matches.extend(
            info
            for month, first, last, info in ISLAMIC_PERIODS
            if h.month == month and first <= h.day <= last
        )
        matches.extend(
            info
            for month, first, last, info in periods
            if month in (None, h.month) and first <= h.day <= last
        )
        if EXTRA_MONDAY_THURSDAY in extra and day.weekday() in WEEKDAY_EVENTS:
            matches.append(WEEKDAY_EVENTS[day.weekday()])
        for info in matches:
            events.append(
                {
                    **info,
                    "night": info["name"] in NIGHT_EVENTS,
                    "date": day.isoformat(),
                    "gregorian": day.isoformat(),
                    "hijri": f"{h.day:02d}-{h.month:02d}-{h.year}",
                }
            )
    return events


def _hijri_or_none(
    day: date, offset: int, month_starts: MonthStarts | None = None
) -> HijriDate | None:
    try:
        return hijri(day, offset, month_starts)
    except (OverflowError, ValueError):
        return None


def find_month_starts(
    start: date,
    count: int = 12,
    offset: int = 0,
    days: int = 400,
    month_starts: MonthStarts | None = None,
) -> list[dict[str, Any]]:
    """First Gregorian day of the next ``count`` Hijri months (after ``start``)."""
    starts: list[dict[str, Any]] = []
    previous = _hijri_or_none(start, offset, month_starts)
    day = start
    while len(starts) < count and day < start + timedelta(days=days):
        day += timedelta(days=1)
        h = _hijri_or_none(day, offset, month_starts)
        if h is None:
            previous = None
            continue
        if previous is not None and h.month != previous.month:
            starts.append(
                {
                    "date": day.isoformat(),
                    "gregorian": day.isoformat(),
                    "month": h.month,
                    "month_name": HIJRI_MONTHS_EN.get(h.month, "?"),
                    "hijri": f"01-{h.month:02d}-{h.year}",
                }
            )
        previous = h
    return starts


def event_span(
    event: dict[str, Any], settings: Settings, tz: ZoneInfo
) -> tuple[datetime, datetime, bool]:
    """Start, end and all-day flag of an event.

    A day is all day. With the Hijri day starting at Maghrib, a night runs
    from Maghrib of the evening before to Fajr of its Gregorian day.
    """
    day = date.fromisoformat(event["gregorian"])
    if event.get("night") and settings.day_start == DAY_START_MAGHRIB:
        eve = day_times(settings, day - timedelta(days=1), tz)
        morning = day_times(settings, day, tz)
        return eve["maghrib"], morning["fajr"], False
    start = datetime(day.year, day.month, day.day, tzinfo=tz)
    return start, start + timedelta(days=1), True


def with_spans(
    events: list[dict[str, Any]], settings: Settings, tz: ZoneInfo
) -> list[dict[str, Any]]:
    """Events with their ``start``, ``end`` and ``all_day``."""
    result = []
    for event in events:
        start, end, all_day = event_span(event, settings, tz)
        result.append({**event, "start": start, "end": end, "all_day": all_day})
    return result


# Longest range the calendar computes at once: ten years.
MAX_CALENDAR_DAYS = 3660


def calendar_items(
    settings: Settings, start: date, end: date, tz: ZoneInfo
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Events and month starts between two days, both included.

    Computed on demand, so the calendar shows past months and years ahead.
    Days outside the Umm al-Qura table (1924-2077) have no event.
    """
    end = min(end, start + timedelta(days=MAX_CALENDAR_DAYS))
    days = (end - start).days + 1
    if days <= 0:
        return [], []
    # Nights start the evening before: look one day further.
    events = find_events(
        start,
        days + 1,
        settings.hijri_offset,
        settings.month_starts,
        settings.extra_events,
    )
    first = datetime(start.year, start.month, start.day, tzinfo=tz)
    events = [
        ev
        for ev in with_spans(events, settings, tz)
        if ev["start"].date() <= end and ev["end"] > first
    ]
    months = find_month_starts(
        start - timedelta(days=1),
        count=days,
        offset=settings.hijri_offset,
        days=days,
        month_starts=settings.month_starts,
    )
    return events, [m for m in months if m["gregorian"] <= end.isoformat()]


# --------------------------------------------------------------------------
# Fasting, sacred nights, Jumu'a and the moments of each prayer (2.5)
# --------------------------------------------------------------------------

# Days when fasting is forbidden: the two Eids and the days of Tashriq.
_FORBIDDEN_FAST = {(10, 1): "eid_al_fitr", (12, 10): "eid_al_adha"}


def _makruh_fast(day: date, h: HijriDate) -> str | None:
    """Disliked fast of a day with no Sunnah of its own: the day of doubt
    (30 Sha'ban), or a Friday or a Saturday fasted alone."""
    if h.month == 8 and h.day == 30:
        return "day_of_doubt"
    if day.weekday() == 4:
        return "friday_alone"
    if day.weekday() == 5:
        return "saturday_alone"
    return None


def fasting(
    day: date,
    offset: int = 0,
    month_starts: MonthStarts | None = None,
    makruh: bool = True,
) -> dict[str, Any]:
    """Fasting on the daytime of a Gregorian day.

    ``recommended`` (Sunnah fast) lists its ``reasons``: ``monday``,
    ``thursday``, ``white_days`` (13-15), ``tasua``, ``ashura``,
    ``dhu_al_hijjah`` (1-8), ``arafat``, ``six_shawwal`` (2-30 Shawwal).
    Ramadan is obligatory, not recommended; the Eids and Tashriq are
    forbidden. With ``makruh``, a day with no Sunnah of its own is
    ``disliked`` when it is the day of doubt (30 Sha'ban) or a Friday or a
    Saturday (fasted alone: with the day before or after it is not, which
    can't be known here). The fast is the daytime, so the Hijri date of the Gregorian
    day is used, whatever the start of the Hijri day.
    """
    h = hijri(day, offset, month_starts)
    forbidden = _FORBIDDEN_FAST.get((h.month, h.day))
    if h.month == 12 and 11 <= h.day <= 13:
        forbidden = "tashriq"
    reasons: list[str] = []
    if h.month != 9 and forbidden is None:
        if day.weekday() == 0:
            reasons.append("monday")
        if day.weekday() == 3:
            reasons.append("thursday")
        if 13 <= h.day <= 15:
            reasons.append("white_days")
        if h.month == 1 and h.day == 9:
            reasons.append("tasua")
        if h.month == 1 and h.day == 10:
            reasons.append("ashura")
        if h.month == 12 and h.day <= 8:
            reasons.append("dhu_al_hijjah")
        if h.month == 12 and h.day == 9:
            reasons.append("arafat")
        if h.month == 10 and h.day >= 2:
            reasons.append("six_shawwal")
    disliked = (
        _makruh_fast(day, h)
        if makruh and h.month != 9 and forbidden is None and not reasons
        else None
    )
    return {
        "date": day.isoformat(),
        "hijri": f"{h.day:02d}-{h.month:02d}-{h.year}",
        "ramadan": h.month == 9,
        "ramadan_day": h.day if h.month == 9 else None,
        "recommended": bool(reasons),
        "reasons": reasons,
        "forbidden": forbidden is not None,
        "forbidden_reason": forbidden,
        "disliked": disliked is not None,
        "disliked_reason": disliked,
    }


def forbidden_days(
    start: date,
    days: int = 400,
    offset: int = 0,
    month_starts: MonthStarts | None = None,
    makruh: bool = True,
) -> list[dict[str, str]]:
    """Days from ``start`` on when fasting is forbidden (``kind`` ``haram``):
    ``eid_al_fitr``, ``eid_al_adha`` and ``tashriq`` (11-13 Dhu al-Hijjah);
    with ``makruh``, also the day of doubt (``kind`` ``makruh``). Fridays and
    Saturdays fasted alone come back every week: they are not listed."""
    result = []
    for i in range(days):
        day = start + timedelta(days=i)
        try:
            h = hijri(day, offset, month_starts)
        except (OverflowError, ValueError):
            continue
        reason = _FORBIDDEN_FAST.get((h.month, h.day))
        if h.month == 12 and 11 <= h.day <= 13:
            reason = "tashriq"
        if reason:
            result.append({"date": day.isoformat(), "reason": reason, "kind": "haram"})
        elif makruh and h.month == 8 and h.day == 30:
            result.append({"date": day.isoformat(), "reason": "day_of_doubt", "kind": "makruh"})
    return result


def sacred_nights(
    day: Day, events: Iterable[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Nights of today and tonight, from Maghrib of the eve to Fajr.

    Whatever the start of the Hijri day chosen, a night such as Laylat
    al-Qadr is the one before its Gregorian day.
    """
    tomorrow = day.today + timedelta(days=1)
    bounds = {
        day.today: (day.yesterday["maghrib"], day.times["fajr"]),
        tomorrow: (day.times["maghrib"], day.tomorrow["fajr"]),
    }
    nights = []
    for event in events:
        if not event.get("night"):
            continue
        gregorian = date.fromisoformat(event["gregorian"])
        if gregorian in bounds:
            start, end = bounds[gregorian]
            nights.append({"name": event["name"], "arabic": event["arabic"], "start": start, "end": end})
    return nights


def jumua(times: dict[str, datetime], settings: Settings, tz: ZoneInfo) -> datetime:
    """Time of the Jumu'a of a Friday: the time set by the mosque, or Dhuhr."""
    dhuhr = times["dhuhr"]
    if settings.jumua_time is None:
        return dhuhr
    local = dhuhr.astimezone(tz)
    return datetime.combine(local.date(), settings.jumua_time, tzinfo=tz)


def next_fridays(today: date, count: int = 2) -> list[date]:
    """Today if it is a Friday, then the next Fridays."""
    first = today + timedelta(days=(4 - today.weekday()) % 7)
    return [first + timedelta(weeks=i) for i in range(count)]


def prayer_moments(
    day: Day, settings: Settings, jumua_times: Iterable[datetime] = ()
) -> list[tuple[datetime, str, str]]:
    """(time, prayer, kind) of every adhan and iqamah of yesterday, today and
    tomorrow, and of the Jumu'a, for the prayer events."""
    moments: list[tuple[datetime, str, str]] = []
    for times in (day.yesterday, day.times, day.tomorrow):
        for prayer in PRAYERS:
            at = times[prayer]
            moments.append((at, prayer, "adhan"))
            moments.append(
                (at + timedelta(minutes=settings.iqamah.get(prayer, 10)), prayer, "iqamah")
            )
    moments.extend((at, "jumua", "adhan") for at in jumua_times)
    return sorted(moments)


_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def day_table(
    settings: Settings, day: date, tz: ZoneInfo
) -> dict[str, Any]:
    """Times of a day for the action ``get_times``: local "HH:MM"."""
    times = day_times(settings, day, tz)
    info = hijri_info(day, settings.hijri_offset, settings.month_starts)

    def hhmm(value: datetime) -> str:
        return value.astimezone(tz).strftime("%H:%M")

    table: dict[str, Any] = {
        "date": day.isoformat(),
        "weekday": _WEEKDAYS[day.weekday()],
        "hijri": f"{info['day']:02d}-{info['month']:02d}-{info['year']}",
        "hijri_date": info["date_full"],
        "imsak": hhmm(imsak(times["fajr"], settings.imsak)),
        **{key: hhmm(value) for key, value in times.items()},
        "iqamah": {
            p: hhmm(times[p] + timedelta(minutes=settings.iqamah.get(p, 10)))
            for p in PRAYERS
        },
    }
    if day.weekday() == 4:
        table["jumua"] = hhmm(jumua(times, settings, tz))
    return table


def qibla_direction(lat: float, lon: float) -> float:
    """Direction of the Kaaba from coordinates, in degrees from North."""
    lat1 = math.radians(lat)
    lat2 = math.radians(KAABA[0])
    dlon = math.radians(KAABA[1] - lon)
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


CARDINALS = (
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
)


def cardinal(degrees: float) -> str:
    """Cardinal point of a direction in degrees."""
    return CARDINALS[round(degrees / 22.5) % 16]

