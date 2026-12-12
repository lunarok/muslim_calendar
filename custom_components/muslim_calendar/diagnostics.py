"""Diagnostics of Muslim Calendar: settings in effect and the times of the day.

Coordinates are rounded to 0.1° (about 10 km) and the location entity is
redacted, so a diagnostics file can be shared in an issue.
"""

from __future__ import annotations

from dataclasses import asdict
from importlib import metadata
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .calculations import month_start_key
from .const import CONF_LAT, CONF_LOCATION, CONF_LON, LOCATION_CUSTOM
from .coordinator import MuslimCalendarConfigEntry

TO_REDACT = {CONF_LAT, CONF_LON}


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
    """Return the diagnostics of an entry."""
    coordinator = entry.runtime_data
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
    location = entry.data.get(CONF_LOCATION, LOCATION_CUSTOM)
    return {
        "entry": {
            "version": f"{entry.version}.{entry.minor_version}",
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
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
        "qibla_direction": round(data.get("qibla_direction", 0.0), 1),
        "last_update_success": coordinator.last_update_success,
        "versions": {
            "adhanpy": _version("adhanpy"),
            "hijridate": _version("hijridate"),
        },
    }
