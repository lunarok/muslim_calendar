"""Prayer times, Hijri dates, events and Qibla: pure functions, no Home Assistant.

Every time is an aware ``datetime`` in the time zone of Home Assistant, so
that sensors, the next prayer and the makruh slots work across midnight.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import hijridate
from adhanpy.astronomy.SolarTime import SolarTime
from adhanpy.calculation.CalculationMethod import CalculationMethod
from adhanpy.calculation.CalculationParameters import CalculationParameters
from adhanpy.calculation.Madhab import Madhab
from adhanpy.calculation.PrayerAdjustments import PrayerAdjustments
from adhanpy.PrayerTimes import PrayerTimes
from adhanpy.util.DateComponents import DateComponents
from adhanpy.util.TimeComponents import TimeComponents

from .const import (
    DAY_START_MAGHRIB,
    DAY_START_MIDNIGHT,
    DEFAULT_IMSAK,
    HIJRI_MONTH_KEYS,
    HIJRI_MONTHS_EN,
    ISLAMIC_EVENTS,
    ISLAMIC_PERIODS,
    MADHAB_HANAFI,
    METHOD_CUSTOM,
    NIGHT_EVENTS,
    PRAYERS,
)

KAABA = (21.4225, 39.8262)

# Methods adhanpy knows by name.
_ADHAN_METHODS = {
    "isna": CalculationMethod.NORTH_AMERICA,
    "mwl": CalculationMethod.MUSLIM_WORLD_LEAGUE,
    "makkah": CalculationMethod.UMM_AL_QURA,
    "egypt": CalculationMethod.EGYPTIAN,
    "karachi": CalculationMethod.KARACHI,
    "koc": CalculationMethod.KUWAIT,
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
# Turkey: Diyanet. Jafari: Shia Ithna Ashari, Leva Institute, Qum.
_ANGLE_METHODS: dict[str, tuple[float, float, dict[str, int], float | None]] = {
    "turkey": (18.0, 17.0, {"sunrise": -7, "dhuhr": 5, "asr": 4, "maghrib": 7}, None),
    "jafari": (16.0, 14.0, {}, 4.0),
}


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
    return params, maghrib_angle


def _floor_minute(value: datetime) -> datetime:
    return value.replace(second=0, microsecond=0)


def day_times(settings: Settings, day: date, tz: ZoneInfo) -> dict[str, datetime]:
    """Return Fajr, Shuruq, Dhuhr, Asr, Maghrib and Isha of a day, adjusted."""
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


def hijri(day: date, offset: int = 0) -> hijridate.Hijri:
    """Hijri date of a Gregorian day (Umm al-Qura), shifted by ``offset`` days."""
    shifted = day + timedelta(days=offset)
    return hijridate.Gregorian(shifted.year, shifted.month, shifted.day).to_hijri()


def hijri_info(day: date, offset: int = 0) -> dict[str, Any]:
    """Day, month, year and English month name of the Hijri date."""
    h = hijri(day, offset)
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


def find_events(start: date, days: int = 400, offset: int = 0) -> list[dict[str, Any]]:
    """Islamic events from ``start`` on, one entry per day of each event.

    ``night`` is True for the events that are a night: the night before the
    Gregorian day of their Hijri date.
    """
    events = []
    for i in range(days):
        day = start + timedelta(days=i)
        try:
            h = hijri(day, offset)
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


def _hijri_or_none(day: date, offset: int) -> hijridate.Hijri | None:
    try:
        return hijri(day, offset)
    except (OverflowError, ValueError):
        return None


def find_month_starts(
    start: date, count: int = 12, offset: int = 0, days: int = 400
) -> list[dict[str, Any]]:
    """First Gregorian day of the next ``count`` Hijri months (after ``start``)."""
    starts: list[dict[str, Any]] = []
    previous = _hijri_or_none(start, offset)
    day = start
    while len(starts) < count and day < start + timedelta(days=days):
        day += timedelta(days=1)
        h = _hijri_or_none(day, offset)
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
    events = find_events(start, days + 1, settings.hijri_offset)
    first = datetime(start.year, start.month, start.day, tzinfo=tz)
    events = [
        ev
        for ev in with_spans(events, settings, tz)
        if ev["start"].date() <= end and ev["end"] > first
    ]
    months = find_month_starts(
        start - timedelta(days=1), count=days, offset=settings.hijri_offset, days=days
    )
    return events, [m for m in months if m["gregorian"] <= end.isoformat()]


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

