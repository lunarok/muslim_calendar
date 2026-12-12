"""Sensors of Muslim Calendar: prayer times, Hijri date, events, makruh slots, Qibla."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import names
from .const import DAY_TIMES, HIJRI_MONTH_KEYS, PRAYERS
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity

type Data = dict[str, Any]


def _hhmm(value: datetime | None) -> str:
    """Local "HH:MM", the format of the attributes since version 2.0."""
    return value.strftime("%H:%M") if value else "--:--"


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _countdown_attrs(at: datetime | None, fast: dict[str, Any] | None) -> dict[str, Any]:
    """Time of the iftar or imsak, and what the fast of that day is."""
    fast = fast or {}
    return {
        "time": _iso(at),
        "date": fast.get("date"),
        "ramadan": fast.get("ramadan", False),
        "recommended": fast.get("recommended", False),
        "reasons": fast.get("reasons", []),
        "forbidden": fast.get("forbidden", False),
        "disliked": fast.get("disliked", False),
    }


def _hijri_date(data: Data, key: str) -> str:
    info = data[key]
    return names.hijri_date(info["day"], info["month"], info["year"], data["names_language"])


def _hijri_attrs(info: dict[str, Any]) -> dict[str, Any]:
    return {
        "hijri_day": info["day"],
        "hijri_month": info["month"],
        "hijri_month_full": info["month_name"],
        "hijri_month_key": info["month_key"],
        "hijri_year": info["year"],
        "hijri_date_full": info["date_full"],
        "hijri_month_arabic": names.month_name(info["month"], "ar"),
        "hijri_date_arabic": names.hijri_date(info["day"], info["month"], info["year"], "ar"),
    }


def _next_months_attrs(data: Data) -> dict[str, Any]:
    attrs: dict[str, Any] = {
        "next_month_name": (data["next_month"] or {}).get("month_name", "")
    }
    for start in data["month_starts"]:
        key = HIJRI_MONTH_KEYS.get(start["month"], f"month_{start['month']}")
        attrs[f"month_{key}"] = start["gregorian"]
    return attrs


def event_attribute_key(name: str) -> str:
    """Attribute key of an event from its English name (``Laylat al-Barahah``
    -> ``laylat_al-barahah``). Part of the public API: automations and the
    card read ``event_<key>``, so the hyphens stay."""
    return name.lower().replace(" ", "_").replace("'", "")


def _events_attrs(data: Data) -> dict[str, Any]:
    nxt = data["next_event"] or {}
    attrs = {
        "next_event_name": nxt.get("name", ""),
        "next_event_date": nxt.get("gregorian", ""),
        "next_event_hijri": nxt.get("hijri", ""),
        "next_event_arabic": nxt.get("arabic", ""),
        # Added in 2.3: a night starts at Maghrib of the evening before.
        "next_event_start": nxt["start"].isoformat() if nxt else "",
        "next_event_end": nxt["end"].isoformat() if nxt else "",
        "next_event_night": bool(nxt.get("night")),
    }
    for name, event in data["event_by_type"].items():
        attrs[f"event_{event_attribute_key(name)}"] = event["gregorian"]
    return attrs


def _local_attrs(value: datetime | None) -> dict[str, Any]:
    """The time in the time zone of the location (2.7.2): Home Assistant
    shows timestamps in its own time zone, which differs while travelling."""
    return {
        "local_time": _hhmm(value),
        "time_zone": str(value.tzinfo) if value else None,
    }


def _next_prayer_attrs(data: Data) -> dict[str, Any]:
    nxt = data["next_prayer"]
    return {
        "next_prayer_key": nxt["key"],
        "next_prayer_name": nxt["name"],
        "next_prayer_time": _hhmm(nxt["time"]),
        "next_prayer_timestamp": nxt["time"].isoformat(),
        "next_prayer_minutes_until": nxt["minutes_until"],
        "next_prayer_iqamah": _hhmm(nxt["iqamah"]),
        "time_zone": str(nxt["time"].tzinfo),
    }


@dataclass(frozen=True, kw_only=True)
class MuslimCalendarSensorDescription(SensorEntityDescription):
    """A sensor: its value, attributes and unique ID of version 2.0."""

    unique_id: str
    value_fn: Callable[[Data], Any]
    attrs_fn: Callable[[Data], dict[str, Any]] | None = None


_ICONS = {
    "fajr": "mdi:weather-sunset-up",
    "shuruq": "mdi:weather-sunset",
    "dhuhr": "mdi:weather-sunny",
    "asr": "mdi:weather-sunset-down",
    "maghrib": "mdi:weather-night",
    "isha": "mdi:weather-night",
}


def _prayer(index: int, key: str) -> MuslimCalendarSensorDescription:
    return MuslimCalendarSensorDescription(
        key=key,
        translation_key=key,
        unique_id=f"prayer_{index}_prayer_times_{key}",
        icon=_ICONS[key],
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["prayer_times"][key],
        attrs_fn=lambda data: _local_attrs(data["prayer_times"][key]),
    )


def _iqamah(index: int, prayer: str) -> MuslimCalendarSensorDescription:
    return MuslimCalendarSensorDescription(
        key=f"iqamah_{prayer}",
        translation_key=f"iqamah_{prayer}",
        unique_id=f"iqamah_{index}_{prayer}",
        icon="mdi:clock-check-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["iqamah_times"][prayer],
        attrs_fn=lambda data: _local_attrs(data["iqamah_times"][prayer]),
    )


SENSORS: tuple[MuslimCalendarSensorDescription, ...] = (
    *(_prayer(i, key) for i, key in enumerate(DAY_TIMES)),
    *(_iqamah(i, prayer) for i, prayer in enumerate(PRAYERS)),
    MuslimCalendarSensorDescription(
        key="imsak",
        translation_key="imsak",
        unique_id="special_imsak",
        icon="mdi:clock-alert-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["imsak"],
        attrs_fn=lambda data: _local_attrs(data["imsak"]),
    ),
    MuslimCalendarSensorDescription(
        key="tahajjud",
        translation_key="tahajjud",
        unique_id="special_tahajud",
        icon="mdi:weather-night",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["tahajjud"],
    ),
    MuslimCalendarSensorDescription(
        key="next_prayer",
        translation_key="next_prayer",
        unique_id="next_prayer",
        icon="mdi:mosque-outline",
        value_fn=lambda data: data["next_prayer"]["name"],
        attrs_fn=_next_prayer_attrs,
    ),
    MuslimCalendarSensorDescription(
        key="next_prayer_time",
        translation_key="next_prayer_time",
        unique_id="next_prayer_time",
        icon="mdi:clock-outline",
        value_fn=lambda data: _hhmm(data["next_prayer"]["time"]),
    ),
    MuslimCalendarSensorDescription(
        key="tomorrow_imsak",
        translation_key="tomorrow_imsak",
        unique_id="tomorrow_imsak",
        icon="mdi:clock-alert-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["tomorrow_imsak"],
    ),
    MuslimCalendarSensorDescription(
        key="tomorrow_prayers",
        translation_key="tomorrow_prayers",
        unique_id="tomorrow_prayers",
        icon="mdi:clock-alert-outline",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["tomorrow_prayer_times"]["fajr"],
        attrs_fn=lambda data: {
            prayer.title(): data["tomorrow_prayer_times"][prayer].isoformat()
            for prayer in PRAYERS
        },
    ),
    MuslimCalendarSensorDescription(
        key="hijri_date",
        translation_key="hijri_date",
        unique_id="hijri_date",
        icon="mdi:calendar",
        value_fn=lambda data: _hijri_date(data, "hijri_info"),
        attrs_fn=lambda data: _hijri_attrs(data["hijri_info"]),
    ),
    MuslimCalendarSensorDescription(
        key="tomorrow_hijri_date",
        translation_key="tomorrow_hijri_date",
        unique_id="tomorrow_hijri_date",
        icon="mdi:calendar",
        value_fn=lambda data: _hijri_date(data, "tomorrow_hijri_info"),
        attrs_fn=lambda data: _hijri_attrs(data["tomorrow_hijri_info"]),
    ),
    MuslimCalendarSensorDescription(
        key="hijri_month",
        translation_key="hijri_month",
        unique_id="hijri_month",
        icon="mdi:moon-waxing-crescent",
        device_class=SensorDeviceClass.ENUM,
        options=list(HIJRI_MONTH_KEYS.values()),
        value_fn=lambda data: data["hijri_info"]["month_key"],
        attrs_fn=lambda data: {
            "hijri_month": data["hijri_info"]["month"],
            "hijri_day": data["hijri_info"]["day"],
            "hijri_year": data["hijri_info"]["year"],
        },
    ),
    MuslimCalendarSensorDescription(
        key="next_months",
        translation_key="next_months",
        unique_id="next_months",
        icon="mdi:calendar-month",
        value_fn=lambda data: (
            names.month_name(data["next_month"]["month"], data["names_language"])
            if data["next_month"]
            else None
        ),
        attrs_fn=_next_months_attrs,
    ),
    MuslimCalendarSensorDescription(
        key="events",
        translation_key="events",
        unique_id="events",
        icon="mdi:star-crescent",
        value_fn=lambda data: (
            names.event_name(data["next_event"]["name"], data["names_language"])
            if data["next_event"]
            else "None"
        ),
        attrs_fn=_events_attrs,
    ),
    # 2.5: countdowns to the next iftar and imsak, every day, and Jumu'a.
    MuslimCalendarSensorDescription(
        key="iftar",
        translation_key="iftar",
        unique_id="ramadan_iftar",
        icon="mdi:food-variant",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value_fn=lambda data: data["iftar_minutes"],
        attrs_fn=lambda data: _countdown_attrs(data["iftar"], data["iftar_fast"]),
    ),
    MuslimCalendarSensorDescription(
        key="suhur",
        translation_key="suhur",
        unique_id="ramadan_imsak",
        icon="mdi:food-off-outline",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value_fn=lambda data: data["imsak_minutes"],
        attrs_fn=lambda data: _countdown_attrs(data["imsak_next"], data["imsak_fast"]),
    ),
    MuslimCalendarSensorDescription(
        key="jumua",
        translation_key="jumua",
        unique_id="jumua",
        icon="mdi:mosque",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data["jumua"],
    ),
    MuslimCalendarSensorDescription(
        key="qibla_direction",
        translation_key="qibla_direction",
        unique_id="qibla_direction",
        icon="mdi:compass",
        native_unit_of_measurement="°",
        suggested_display_precision=1,
        value_fn=lambda data: round(data["qibla_direction"], 1),
        attrs_fn=lambda data: {
            "qibla_degrees": round(data["qibla_direction"], 1),
            "qibla_cardinal": data["qibla_cardinal"],
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            (MuslimCalendarSensor(coordinator, description) for description in SENSORS),
            config_subentry_id=subentry_id,
        )


class MuslimCalendarSensor(MuslimCalendarEntity, SensorEntity):
    """A Muslim Calendar sensor."""

    entity_description: MuslimCalendarSensorDescription

    def __init__(
        self,
        coordinator: MuslimCalendarCoordinator,
        description: MuslimCalendarSensorDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key, description.unique_id)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Return the state."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)
