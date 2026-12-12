"""Diagnostics of Muslim Calendar: settings in effect and the times of the day.

Coordinates are rounded to 0.1° (about 10 km), the location entity and the
targets of the notification are redacted, so a diagnostics file can be shared in an issue.
"""

from __future__ import annotations

from dataclasses import asdict
from importlib import metadata
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .calculations import month_start_key
from .const import (
    CONF_LAT,
    CONF_LOCATION,
    CONF_LON,
    CONF_NOTIFY_ACTION,
    CONF_NOTIFY_ENTITIES,
    LOCATION_CUSTOM,
)
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator

# The targets of the notification may hold account IDs (3.0).
TO_REDACT = {CONF_LAT, CONF_LON, CONF_NOTIFY_ACTION, CONF_NOTIFY_ENTITIES}


def _version(package: str) -> str | None:
    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return None


def _iso(values: dict[str, Any]) -> dict[str, Any]:
    return {key: value.isoformat() for key, value in values.items()}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: MuslimCalendarConfigEntry
) -> dict[str, Any]:
    """Return the diagnostics of the entry: shared settings, then each location."""
    return {
        "entry": {
            "version": f"{entry.version}.{entry.minor_version}",
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        },
        "locations": [
            _location(coordinator) for coordinator in (entry.runtime_data or {}).values()
        ],
        "versions": {
            "adhanpy": _version("adhanpy"),
            "hijridate": _version("hijridate"),
        },
    }


def _location(coordinator: MuslimCalendarCoordinator) -> dict[str, Any]:
    data = coordinator.data or {}
    settings = coordinator.settings
    effective = asdict(settings) if settings else {}
    if settings:
        effective["lat"] = round(settings.lat, 1)
        effective["lon"] = round(settings.lon, 1)
        effective["month_starts"] = {
            month_start_key(*month): first.isoformat()
            for month, first in sorted(settings.month_starts.items())
        }
        effective["extra_events"] = sorted(settings.extra_events)
        effective["jumua_time"] = (
            settings.jumua_time.isoformat() if settings.jumua_time else None
        )
    subentry = coordinator.subentry
    location = subentry.data.get(CONF_LOCATION, LOCATION_CUSTOM)
    return {
        "subentry": {
            "title": subentry.title,
            "data": async_redact_data(dict(subentry.data), TO_REDACT),
            "location_kind": location.split(".")[0],
            "legacy_unique_ids": coordinator.uses_legacy_ids,
        },
        "settings": effective,
        "time_zone": str(coordinator.time_zone()),
        "today": str(data.get("today")),
        "prayer_times": _iso(data.get("prayer_times", {})),
        "iqamah_times": _iso(data.get("iqamah_times", {})),
        "imsak": data["imsak"].isoformat() if "imsak" in data else None,
        "forbidden_slots": _iso(data.get("forbidden_slots", {})),
        "hijri": data.get("hijri_info"),
        "next_event": (data.get("next_event") or {}).get("name"),
        "ramadan": data.get("ramadan"),
        "jumua": data["jumua"].isoformat() if data.get("jumua") else None,
        "qibla_direction": round(data.get("qibla_direction", 0.0), 1),
        "adhan_enabled": dict(coordinator.adhan_enabled),
        "iqamah_enabled": dict(coordinator.iqamah_enabled),
        "adhan_configured": coordinator.adhan.configured,
        "adhan_pause_players": len(coordinator.adhan.pause_players),
        "adhan_resume": coordinator.adhan.resume,
        # Actions at a prayer and notification (3.0): counts, last run and
        # last error, without the actions or the targets themselves.
        **coordinator.automations.diagnostics(),
        "last_update_success": coordinator.last_update_success,
    }
