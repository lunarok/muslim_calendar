"""Coordinator of Muslim Calendar: computes the day, then follows the clock.

The heavy part (prayer times, Hijri calendar, events) is computed each hour
and at midnight. What depends on the current minute (next prayer, makruh
slot, Tahajjud of the current night) is recomputed every minute, without
calculation, so that these sensors never stay frozen.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import calculations as calc
from .const import (
    CONF_ASR_MADHAB,
    CONF_FAJR_ANGLE,
    CONF_GHURUB_OFFSET,
    CONF_HIJRI_OFFSET,
    CONF_ISHA_ANGLE,
    CONF_ISTIWA_OFFSET,
    CONF_LAT,
    CONF_LOCATION,
    CONF_LON,
    CONF_METHOD,
    CONF_NAMES_LANGUAGE,
    CONF_TULU_OFFSET,
    DEFAULT_ADJUST,
    DEFAULT_GHURUB,
    DEFAULT_IQAMAH,
    DEFAULT_ISTIWA,
    DEFAULT_LAT,
    DEFAULT_LON,
    DEFAULT_METHOD,
    DEFAULT_TULU,
    DEVICE_MANUFACTURER,
    DEVICE_MODEL,
    DEVICE_NAME,
    DOMAIN,
    LOCATION_CUSTOM,
    MADHAB_SHAFI,
    PRAYERS,
    adjust_key,
    iqamah_key,
)
from .names import DEFAULT_NAMES_LANGUAGE

_LOGGER = logging.getLogger(__name__)

type MuslimCalendarConfigEntry = ConfigEntry[MuslimCalendarCoordinator]


def entry_config(entry: ConfigEntry) -> dict[str, Any]:
    """Settings of an entry: the options, over the data of the first setup."""
    return {**entry.data, **entry.options}


class MuslimCalendarCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Compute the prayer times and the Hijri calendar of one location."""

    config_entry: MuslimCalendarConfigEntry

    def __init__(self, hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(hours=1),
        )
        self.config = entry_config(entry)
        self._day: calc.Day | None = None
        self._settings_cache: calc.Settings | None = None
        self._unsub_minute: CALLBACK_TYPE | None = None

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------

    @property
    def device_info(self) -> DeviceInfo:
        """The single device of the entry.

        Its identifier comes from the location chosen at the first setup, as in
        version 2.0, and stays the same when the location changes in options.
        """
        location = self.config_entry.data.get(CONF_LOCATION, LOCATION_CUSTOM)
        return DeviceInfo(
            identifiers={(DOMAIN, f"{DOMAIN}_{location}")},
            name=DEVICE_NAME,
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
        )

    def _time_zone(self) -> ZoneInfo:
        return dt_util.get_default_time_zone()

    # ------------------------------------------------------------------
    # Updates
    # ------------------------------------------------------------------

    async def _async_update_data(self) -> dict[str, Any]:
        """Compute the day, then the values that depend on the minute."""
        settings = self._settings()
        tz = self._time_zone()
        today = dt_util.now(tz).date()
        try:
            day, static = await self.hass.async_add_executor_job(
                _compute_static, settings, today, tz
            )
        except Exception as err:  # adhanpy raises bare errors at high latitudes
            raise UpdateFailed(f"Prayer times calculation failed: {err}") from err
        self._day = day
        self._settings_cache = settings
        static["names_language"] = self.config.get(CONF_NAMES_LANGUAGE, DEFAULT_NAMES_LANGUAGE)
        return {**static, **self._dynamic(dt_util.now(tz))}

    def _dynamic(self, now: datetime) -> dict[str, Any]:
        """Values that change with the current minute."""
        day, settings = self._day, self._settings_cache
        assert day is not None and settings is not None
        slots = calc.forbidden_slots(day, settings)
        return {
            "now": now,
            "next_prayer": calc.next_prayer(day, settings, now),
            "forbidden_now": 1 if calc.in_forbidden_slot(slots, now) else 0,
            "tahajjud": calc.current_tahajjud(day, now),
        }

    @callback
    def async_start_clock(self) -> None:
        """Recompute the minute-dependent values at the start of each minute."""

        @callback
        def _tick(now: datetime) -> None:
            if self._day is None or self.data is None:
                return
            local = dt_util.as_local(now)
            if local.date() != self._day.today:
                # New day: compute it (also done by the hourly refresh).
                self.hass.async_create_task(self.async_refresh())
                return
            self.data = {**self.data, **self._dynamic(local)}
            self.async_update_listeners()

        self._unsub_minute = async_track_time_change(self.hass, _tick, second=0)
        self.config_entry.async_on_unload(self._unsub_minute)


def _compute_static(
    settings: calc.Settings, today, tz: ZoneInfo
) -> tuple[calc.Day, dict[str, Any]]:
    """Everything that only changes with the day (runs in the executor)."""
    day = calc.compute_day(settings, today, tz)
    tomorrow = today + timedelta(days=1)
    events = calc.find_events(today, offset=settings.hijri_offset)
    index: dict[str, dict[str, Any]] = {}
    for event in events:
        index.setdefault(event["name"], event)
    month_starts = calc.find_month_starts(today, offset=settings.hijri_offset)
    slots = calc.forbidden_slots(day, settings)
    qibla = calc.qibla_direction(settings.lat, settings.lon)
    return day, {
        "today": today,
        "prayer_times": day.times,
        "iqamah_times": day.iqamah,
        "imsak": calc.imsak(day.times["fajr"]),
        "tomorrow_prayer_times": day.tomorrow,
        "tomorrow_imsak": calc.imsak(day.tomorrow["fajr"]),
        "forbidden_slots": slots,
        "hijri_info": calc.hijri_info(today, settings.hijri_offset),
        "tomorrow_hijri_info": calc.hijri_info(tomorrow, settings.hijri_offset),
        "month_starts": month_starts,
        "next_month": month_starts[0] if month_starts else None,
        "all_events": events,
        "next_event": events[0] if events else None,
        "event_by_type": index,
        "qibla_direction": qibla,
        "qibla_cardinal": calc.cardinal(qibla),
        "latitude": settings.lat,
        "longitude": settings.lon,
    }
