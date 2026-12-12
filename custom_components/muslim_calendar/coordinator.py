"""Coordinator of Muslim Calendar: computes the day, then follows the clock.

The heavy part (prayer times, Hijri calendar, events) is computed each hour
and at midnight. What depends on the current minute (next prayer, makruh
slot, Tahajjud of the current night, Hijri date that changes at Maghrib) is
recomputed every minute, without calculation, so that these sensors never
stay frozen. When the location is a person, a phone or a zone, a move of
more than about 1 km recomputes the day at once.

Since 2.5 there is one coordinator per location (config subentry). Its
settings are the shared settings of the entry (Hijri calendar, names,
additional events) with the settings of the location over them. At each
adhan and iqamah it fires ``muslim_calendar_prayer`` on the bus and, since
2.7, plays the adhan when the location has players and its switch is on.
Since 3.0 it also runs the actions at a prayer and sends the notification
of the location (``prayer_actions``).
"""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from datetime import datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import calculations as calc
from .adhan import AdhanPlayer
from .const import (
    ADHAN_DEFAULT_OFF,
    ADHAN_PRAYERS,
    ATTR_ADHAN_ENABLED,
    ATTR_IQAMAH_ENABLED,
    CONF_ASR_MADHAB,
    CONF_DEVICE_IDENTIFIER,
    CONF_EXTRA_EVENTS,
    CONF_FAJR_ANGLE,
    CONF_GHURUB_OFFSET,
    CONF_HIGH_LATITUDE_RULE,
    CONF_HIJRI_DAY_START,
    CONF_HIJRI_OFFSET,
    CONF_IMSAK_OFFSET,
    CONF_ISHA_ANGLE,
    CONF_ISTIWA_OFFSET,
    CONF_JUMUA_TIME,
    CONF_LAT,
    CONF_LOCATION,
    CONF_LON,
    CONF_MAKRUH_FASTS,
    CONF_METHOD,
    CONF_MONTH_STARTS,
    CONF_NAMES_LANGUAGE,
    CONF_TULU_OFFSET,
    CONF_UNIQUE_ID_PREFIX,
    DEFAULT_ADJUST,
    DEFAULT_EXTRA_EVENTS,
    DEFAULT_GHURUB,
    DEFAULT_HIGH_LATITUDE_RULE,
    DEFAULT_HIJRI_DAY_START,
    DEFAULT_IMSAK,
    DEFAULT_IQAMAH,
    DEFAULT_ISTIWA,
    DEFAULT_LAT,
    DEFAULT_LON,
    DEFAULT_MAKRUH_FASTS,
    DEFAULT_METHOD,
    DEFAULT_TULU,
    DEVICE_MANUFACTURER,
    DEVICE_MODEL,
    DOMAIN,
    EVENT_PRAYER,
    JUMUA_DURATION_MINUTES,
    KIND_ADHAN,
    LOCATION_CUSTOM,
    MADHAB_SHAFI,
    PRAYERS,
    adjust_key,
    iqamah_key,
)
from .names import DEFAULT_NAMES_LANGUAGE
from .prayer_actions import PrayerAutomations

_LOGGER = logging.getLogger(__name__)

# A move smaller than this (in degrees, about 1 km) doesn't recompute the day:
# the times change by less than a few seconds.
MIN_MOVE = 0.01

type MuslimCalendarConfigEntry = ConfigEntry[dict[str, MuslimCalendarCoordinator]]
type PrayerListener = Callable[[str, str, datetime], None]


def entry_config(entry: ConfigEntry) -> dict[str, Any]:
    """Settings of an entry: the options, over the data of the first setup."""
    return {**entry.data, **entry.options}


def location_config(entry: ConfigEntry, subentry: ConfigSubentry) -> dict[str, Any]:
    """Settings of a location: its own, over the shared settings of the entry."""
    return {**entry_config(entry), **subentry.data}


def parse_time(value: Any) -> time | None:
    """A time of the form "13:30" or "13:30:00", or None."""
    if not value:
        return None
    try:
        return time.fromisoformat(str(value))
    except ValueError:
        return None


class MuslimCalendarCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Compute the prayer times and the Hijri calendar of one location."""

    config_entry: MuslimCalendarConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: MuslimCalendarConfigEntry,
        subentry: ConfigSubentry,
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {subentry.title}",
            update_interval=timedelta(hours=1),
        )
        self.subentry = subentry
        self.config = location_config(entry, subentry)
        self._day: calc.Day | None = None
        self._settings_cache: calc.Settings | None = None
        self._tz: ZoneInfo | None = None
        self._unsub_minute: CALLBACK_TYPE | None = None
        self._last_tick: datetime | None = None
        self._prayer_listeners: list[PrayerListener] = []
        # Player of the adhan and state of its switches (2.7), restored by
        # the switches.
        self.adhan = AdhanPlayer(hass, self.config, subentry.title)
        self.adhan_enabled: dict[str, bool] = {
            prayer: prayer not in ADHAN_DEFAULT_OFF for prayer in ADHAN_PRAYERS
        }
        # Switches of the call at the iqamah (2.7.1).
        self.iqamah_enabled: dict[str, bool] = dict.fromkeys(PRAYERS, True)
        self.unique_id_prefix: str = subentry.data.get(
            CONF_UNIQUE_ID_PREFIX, subentry.subentry_id
        )
        self.uses_legacy_ids = self.unique_id_prefix == DOMAIN
        # Actions at a prayer and notification (3.0), set up with the entry.
        self.automations = PrayerAutomations(hass, self)

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------

    def unique_id(self, key: str) -> str:
        """Unique ID of an entity of this location.

        A location migrated from an entry of 2.4 keeps the IDs of that entry
        (``muslim_calendar_<key>`` for the entry of version 2.0); a location
        added later uses its subentry ID.
        """
        return f"{self.unique_id_prefix}_{key}"

    @property
    def device_identifier(self) -> str:
        """Identifier of the device of the location (kept by the migration)."""
        return self.subentry.data.get(CONF_DEVICE_IDENTIFIER, self.subentry.subentry_id)

    @property
    def device_id(self) -> str | None:
        """ID of the device in the device registry."""
        device = dr.async_get(self.hass).async_get_device(
            identifiers={(DOMAIN, self.device_identifier)}
        )
        return device.id if device else None

    @property
    def device_info(self) -> DeviceInfo:
        """The device of the location, named after it."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.device_identifier)},
            name=self.subentry.title,
            manufacturer=DEVICE_MANUFACTURER,
            model=DEVICE_MODEL,
            entry_type=DeviceEntryType.SERVICE,
        )

    def _coordinates(self) -> tuple[float, float]:
        """Coordinates of the location: live for a zone or a tracker."""
        location = self.config.get(CONF_LOCATION, LOCATION_CUSTOM)
        if location != LOCATION_CUSTOM and (state := self.hass.states.get(location)):
            lat = state.attributes.get("latitude")
            lon = state.attributes.get("longitude")
            if lat is not None and lon is not None:
                return float(lat), float(lon)
        return (
            float(self.config.get(CONF_LAT, DEFAULT_LAT)),
            float(self.config.get(CONF_LON, DEFAULT_LON)),
        )

    def _settings(self) -> calc.Settings:
        config = self.config
        lat, lon = self._coordinates()
        return calc.Settings(
            lat=lat,
            lon=lon,
            method=config.get(CONF_METHOD, DEFAULT_METHOD),
            adjustments={p: int(config.get(adjust_key(p), DEFAULT_ADJUST)) for p in PRAYERS},
            iqamah={p: int(config.get(iqamah_key(p), DEFAULT_IQAMAH[p])) for p in PRAYERS},
            fajr_angle=config.get(CONF_FAJR_ANGLE),
            isha_angle=config.get(CONF_ISHA_ANGLE),
            asr_madhab=config.get(CONF_ASR_MADHAB, MADHAB_SHAFI),
            hijri_offset=int(config.get(CONF_HIJRI_OFFSET, 0)),
            tulu=int(config.get(CONF_TULU_OFFSET, DEFAULT_TULU)),
            istiwa=int(config.get(CONF_ISTIWA_OFFSET, DEFAULT_ISTIWA)),
            ghurub=int(config.get(CONF_GHURUB_OFFSET, DEFAULT_GHURUB)),
            imsak=int(config.get(CONF_IMSAK_OFFSET, DEFAULT_IMSAK)),
            day_start=config.get(CONF_HIJRI_DAY_START, DEFAULT_HIJRI_DAY_START),
            high_latitude_rule=config.get(
                CONF_HIGH_LATITUDE_RULE, DEFAULT_HIGH_LATITUDE_RULE
            ),
            month_starts=calc.parse_month_starts(config.get(CONF_MONTH_STARTS)),
            extra_events=frozenset(config.get(CONF_EXTRA_EVENTS, DEFAULT_EXTRA_EVENTS)),
            jumua_time=parse_time(config.get(CONF_JUMUA_TIME)),
            makruh_fasts=bool(config.get(CONF_MAKRUH_FASTS, DEFAULT_MAKRUH_FASTS)),
        )

    @property
    def day(self) -> calc.Day | None:
        """Times of yesterday, today and tomorrow, of the last calculation."""
        return self._day

    @property
    def settings(self) -> calc.Settings | None:
        """Settings of the last calculation."""
        return self._settings_cache

    def time_zone(self) -> ZoneInfo:
        """Time zone of the location (2.7.2), that of Home Assistant before
        the first calculation."""
        return self._tz or dt_util.get_default_time_zone()

    def _time_zone_of(self, lat: float, lon: float) -> ZoneInfo:
        """Time zone at the coordinates of the location (runs in the executor).

        Home keeps the time zone of Home Assistant. A person or a phone that
        travels, a zone or custom coordinates get the time zone of where they
        are, so that their times and their day follow the local clock.
        """
        default = dt_util.get_default_time_zone()
        if self.config.get(CONF_LOCATION) == "zone.home":
            return default
        name = calc.time_zone_at(lat, lon)
        if name is None:
            return default
        try:
            return ZoneInfo(name)
        except (ValueError, KeyError, OSError):
            return default

    # ------------------------------------------------------------------
    # Updates
    # ------------------------------------------------------------------

    async def _async_update_data(self) -> dict[str, Any]:
        """Compute the day, then the values that depend on the minute."""
        settings = self._settings()
        tz = await self.hass.async_add_executor_job(
            self._time_zone_of, settings.lat, settings.lon
        )
        if self._tz is not None and tz != self._tz:
            _LOGGER.info("%s is now in the time zone %s", self.subentry.title, tz)
        self._tz = tz
        today = dt_util.now(tz).date()
        try:
            day, static = await self.hass.async_add_executor_job(
                _compute_static, settings, today, tz
            )
        except Exception as err:  # any error of the calculation
            raise UpdateFailed(f"Prayer times calculation failed: {err}") from err
        self._day = day
        self._settings_cache = settings
        static["names_language"] = self.config.get(CONF_NAMES_LANGUAGE, DEFAULT_NAMES_LANGUAGE)
        return {**static, **self._dynamic(dt_util.now(tz), static)}

    def _dynamic(self, now: datetime, static: dict[str, Any]) -> dict[str, Any]:
        """Values that change with the current minute."""
        day, settings = self._day, self._settings_cache
        assert day is not None and settings is not None
        slots = static["forbidden_slots"]
        current = calc.current_slot(slots, now)
        # The Hijri date of now: it changes at Maghrib or at midnight.
        hijri_day = calc.hijri_day_of(day, settings, now)
        infos = static["hijri_by_day"]
        upcoming = [ev for ev in static["all_events"] if ev["end"] > now]
        index: dict[str, dict[str, Any]] = {}
        for event in upcoming:
            index.setdefault(event["name"], event)
        # Ramadan follows the Hijri date of now (from Maghrib of the eve
        # when the day starts at Maghrib); the fast follows the daytime.
        fasts = static["fasting"]
        # Countdowns to the next iftar and imsak, every day: Ramadan, Sunnah
        # fasts or days made up. ``fast`` is the day of that fast.
        iftar_fast, iftar = next(
            ((fast, times["maghrib"]) for fast, times in fasts if times["maghrib"] > now),
            (None, None),
        )
        imsak_fast, suhur_end = next(
            (
                (fast, calc.imsak(times["fajr"], settings.imsak))
                for fast, times in fasts
                if calc.imsak(times["fajr"], settings.imsak) > now
            ),
            (None, None),
        )
        nights = [n for n in static["sacred_nights"] if n["start"] <= now < n["end"]]
        jumua = next(
            (
                at
                for at in static["jumua_times"]
                if now < at + timedelta(minutes=JUMUA_DURATION_MINUTES)
            ),
            static["jumua_times"][-1],
        )
        return {
            "now": now,
            "ramadan": infos[hijri_day]["month"] == 9,
            "iftar": iftar,
            "iftar_minutes": _minutes_until(iftar, now),
            "iftar_fast": iftar_fast,
            "imsak_next": suhur_end,
            "imsak_fast": imsak_fast,
            "imsak_minutes": _minutes_until(suhur_end, now),
            "sacred_night": nights[0] if nights else None,
            "jumua": jumua,
            "next_prayer": calc.next_prayer(day, settings, now),
            "forbidden_now": 1 if current else 0,
            "forbidden_current": current,
            "tahajjud": calc.current_tahajjud(day, now),
            "hijri_info": infos[hijri_day],
            "tomorrow_hijri_info": infos[hijri_day + timedelta(days=1)],
            "upcoming_events": upcoming,
            "next_event": upcoming[0] if upcoming else None,
            "event_by_type": index,
        }

    @callback
    def async_start_clock(self) -> None:
        """Recompute the minute-dependent values at the start of each minute."""

        @callback
        def _tick(now: datetime) -> None:
            if self._day is None or self.data is None:
                return
            # The day of the location, in its own time zone (2.7.2).
            local = now.astimezone(self.time_zone())
            self._fire_prayer_events(local)
            if local.date() != self._day.today:
                # New day: compute it (also done by the hourly refresh).
                self.hass.async_create_task(self.async_refresh())
                return
            self.data = {**self.data, **self._dynamic(local, self.data)}
            self.async_update_listeners()

        self._last_tick = dt_util.now(self.time_zone())
        self._unsub_minute = async_track_time_change(self.hass, _tick, second=0)
        self.config_entry.async_on_unload(self._unsub_minute)

        location = self.config.get(CONF_LOCATION, LOCATION_CUSTOM)
        if location != LOCATION_CUSTOM:
            self.config_entry.async_on_unload(
                async_track_state_change_event(self.hass, location, self._on_move)
            )

    def call_enabled(self, prayer: str, kind: str) -> bool:
        """Whether the switch of the adhan (or of the iqamah) of a prayer is on."""
        switches = self.adhan_enabled if kind == KIND_ADHAN else self.iqamah_enabled
        return switches.get(prayer, True)

    @callback
    def async_add_prayer_listener(self, listener: PrayerListener) -> CALLBACK_TYPE:
        """Call ``listener(prayer, kind, time)`` at each adhan and iqamah."""
        self._prayer_listeners.append(listener)

        @callback
        def _remove() -> None:
            self._prayer_listeners.remove(listener)

        return _remove

    @callback
    def _fire_prayer_events(self, now: datetime) -> None:
        """Fire the adhans and iqamahs whose time came since the last tick.

        Times are whole minutes and the clock ticks at second 0, so an event
        fires at its minute. Nothing fires for what passed before the start
        of Home Assistant.
        """
        last, self._last_tick = self._last_tick, now
        if last is None or self.data is None:
            return
        for at, prayer, kind in self.data["prayer_moments"]:
            if not last < at <= now:
                continue
            data = {
                "entry_id": self.config_entry.entry_id,
                "subentry_id": self.subentry.subentry_id,
                "device_id": self.device_id,
                "location": self.subentry.title,
                "prayer": prayer,
                "kind": kind,
                "time": at.isoformat(),
            }
            enabled = self.call_enabled(prayer, kind)
            data[ATTR_ADHAN_ENABLED if kind == KIND_ADHAN else ATTR_IQAMAH_ENABLED] = enabled
            self.hass.bus.async_fire(EVENT_PRAYER, data)
            self.adhan.on_prayer(prayer, kind, at, enabled)
            for listener in list(self._prayer_listeners):
                listener(prayer, kind, at)
        # Actions and notification (3.0), in the background.
        self.automations.on_tick(last, now)

    @callback
    def _on_move(self, event: Event[EventStateChangedData]) -> None:
        """Recompute at once when the person, phone or zone moves.

        Times and Qibla were only updated at the hourly refresh before 2.3.
        """
        settings = self._settings_cache
        new = event.data["new_state"]
        if settings is None or new is None:
            return
        lat, lon = new.attributes.get("latitude"), new.attributes.get("longitude")
        if lat is None or lon is None:
            return
        if abs(float(lat) - settings.lat) < MIN_MOVE and abs(float(lon) - settings.lon) < MIN_MOVE:
            return
        _LOGGER.debug("Location %s moved, recomputing the prayer times", event.data["entity_id"])
        # The debouncer of the coordinator spaces refreshes while travelling.
        self.hass.async_create_task(self.async_request_refresh())


def _compute_static(
    settings: calc.Settings, today, tz: ZoneInfo
) -> tuple[calc.Day, dict[str, Any]]:
    """Everything that only changes with the day (runs in the executor)."""
    day = calc.compute_day(settings, today, tz)
    # Events from today on. With the day starting at Maghrib, a night whose
    # Gregorian day is tomorrow already starts this evening.
    events = calc.with_spans(
        calc.find_events(
            today,
            offset=settings.hijri_offset,
            month_starts=settings.month_starts,
            extra=settings.extra_events,
        ),
        settings,
        tz,
    )
    # The nights of today and tonight are those of today and tomorrow, which
    # may already be past in ``events`` (the night of today ends at Fajr).
    nights = calc.sacred_nights(
        day,
        calc.find_events(
            today,
            days=2,
            offset=settings.hijri_offset,
            month_starts=settings.month_starts,
            extra=settings.extra_events,
        ),
    )
    fridays = calc.next_fridays(today)
    jumua_times = [
        calc.jumua(
            day.times if friday == today else calc.day_times(settings, friday, tz),
            settings,
            tz,
        )
        for friday in fridays
    ]
    fasting = [
        (
            calc.fasting(
                today + timedelta(days=i),
                settings.hijri_offset,
                settings.month_starts,
                settings.makruh_fasts,
            ),
            times,
        )
        for i, times in enumerate((day.times, day.tomorrow))
    ]
    hijri_by_day = {
        today + timedelta(days=i): calc.hijri_info(
            today + timedelta(days=i), settings.hijri_offset, settings.month_starts
        )
        for i in range(3)
    }
    month_starts = calc.find_month_starts(
        today, offset=settings.hijri_offset, month_starts=settings.month_starts
    )
    slots = calc.forbidden_slots(day, settings)
    qibla = calc.qibla_direction(settings.lat, settings.lon)
    return day, {
        "today": today,
        "prayer_times": day.times,
        "iqamah_times": day.iqamah,
        "imsak": calc.imsak(day.times["fajr"], settings.imsak),
        "tomorrow_prayer_times": day.tomorrow,
        "tomorrow_imsak": calc.imsak(day.tomorrow["fajr"], settings.imsak),
        "forbidden_slots": slots,
        "hijri_by_day": hijri_by_day,
        "hijri_day_start": settings.day_start,
        "month_starts": month_starts,
        "next_month": month_starts[0] if month_starts else None,
        "all_events": events,
        "fasting": fasting,
        "sacred_nights": nights,
        "forbidden_days": calc.forbidden_days(
            today,
            offset=settings.hijri_offset,
            month_starts=settings.month_starts,
            makruh=settings.makruh_fasts,
        ),
        "jumua_times": jumua_times,
        "prayer_moments": calc.prayer_moments(
            day, settings, [at for at in jumua_times if at.date() <= today + timedelta(days=1)]
        ),
        "qibla_direction": qibla,
        "qibla_cardinal": calc.cardinal(qibla),
        "latitude": settings.lat,
        "longitude": settings.lon,
    }


def _minutes_until(at: datetime | None, now: datetime) -> int | None:
    if at is None:
        return None
    return max(0, math.ceil((at - now).total_seconds() / 60))
