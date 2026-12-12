"""Binary sensors of Muslim Calendar: makruh times, fasting, Ramadan, sacred nights."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors of each location."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [
                MakruhTimeSensor(coordinator),
                FastingRecommendedSensor(coordinator),
                FastingForbiddenSensor(coordinator),
                RamadanSensor(coordinator),
                SacredNightSensor(coordinator),
            ],
            config_subentry_id=subentry_id,
        )


class MakruhTimeSensor(MuslimCalendarEntity, BinarySensorEntity):
    """On during one of the three makruh times.

    Replaces ``sensor.<entry>_makruh_ibadah`` (0/1). ``current`` says which
    one: ``tulu`` (after sunrise), ``istiwa`` (before noon) or ``ghurub``
    (before sunset).
    """

    _attr_icon = "mdi:cancel"

    def __init__(self, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "makruh_time", "makruh_time")

    @property
    def is_on(self) -> bool:
        """Return True during a makruh time."""
        return self.coordinator.data["forbidden_current"] is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Which time it is, and the three times of the day."""
        data = self.coordinator.data
        return {
            "current": data["forbidden_current"],
            **{key: value.isoformat() for key, value in data["forbidden_slots"].items()},
        }


class FastingRecommendedSensor(MuslimCalendarEntity, BinarySensorEntity):
    """On when fasting today is a Sunnah (Monday, white days, Arafat...).

    ``reasons`` says why. ``tomorrow`` and ``tomorrow_reasons`` are there
    to prepare the suhur the evening before. Off in Ramadan (the fast is
    obligatory) and on the days when fasting is forbidden.
    """

    _attr_icon = "mdi:food-off"

    def __init__(self, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "fasting_recommended", "fasting_recommended")

    @property
    def is_on(self) -> bool:
        """Return True if fasting today is recommended."""
        today, _ = self.coordinator.data["fasting"][0]
        return today["recommended"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Reasons, today and tomorrow."""
        (today, _), (tomorrow, _) = self.coordinator.data["fasting"]
        return {
            "reasons": today["reasons"],
            "forbidden": today["forbidden"],
            "forbidden_reason": today["forbidden_reason"],
            "tomorrow": tomorrow["recommended"],
            "tomorrow_reasons": tomorrow["reasons"],
            "tomorrow_forbidden": tomorrow["forbidden"],
        }


class FastingForbiddenSensor(MuslimCalendarEntity, BinarySensorEntity):
    """On on the days when fasting is forbidden: the two Eids and the days
    of Tashriq (11-13 Dhu al-Hijjah), ``kind`` ``haram``; and, with the
    option of disliked fasts (on by default), the day of doubt and a Friday
    or a Saturday with no Sunnah of its own, ``kind`` ``makruh``.

    ``reason`` says which; ``next_date`` / ``next_reason`` and ``upcoming``
    (about a year ahead, without the weekly Fridays and Saturdays) list the
    coming ones.
    """

    _attr_icon = "mdi:food-off-outline"

    def __init__(self, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "fasting_forbidden", "fasting_forbidden")

    @property
    def is_on(self) -> bool:
        """Return True if fasting today is forbidden."""
        today, _ = self.coordinator.data["fasting"][0]
        return today["forbidden"] or today["disliked"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Reason today, tomorrow, and the coming forbidden days."""
        data = self.coordinator.data
        (today, _), (tomorrow, _) = data["fasting"]
        upcoming = [d for d in data["forbidden_days"] if d["date"] > today["date"]]
        nxt = upcoming[0] if upcoming else {}
        return {
            "reason": _reason(today),
            "kind": _kind(today),
            "tomorrow": tomorrow["forbidden"] or tomorrow["disliked"],
            "tomorrow_reason": _reason(tomorrow),
            "tomorrow_kind": _kind(tomorrow),
            "next_date": nxt.get("date"),
            "next_reason": nxt.get("reason"),
            "next_kind": nxt.get("kind"),
            "upcoming": upcoming,
        }


class RamadanSensor(MuslimCalendarEntity, BinarySensorEntity):
    """On during Ramadan.

    With the Hijri day starting at Maghrib, it turns on at Maghrib of the eve
    of the 1st (first Tarawih) and off at Maghrib of the last day.
    ``fasting_today`` is the fast of the daytime of today.
    """

    _attr_icon = "mdi:star-crescent"

    def __init__(self, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "ramadan", "ramadan")

    @property
    def is_on(self) -> bool:
        """Return True during Ramadan."""
        return self.coordinator.data["ramadan"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Day of Ramadan, last ten nights, fast of today and tomorrow."""
        data = self.coordinator.data
        info = data["hijri_info"]
        (today, _), (tomorrow, _) = data["fasting"]
        ramadan = data["ramadan"]
        return {
            "day": info["day"] if ramadan else None,
            "last_ten_nights": ramadan and info["day"] >= 21,
            "fasting_today": today["ramadan"],
            "fasting_day": today["ramadan_day"],
            "fasting_tomorrow": tomorrow["ramadan"],
        }


class SacredNightSensor(MuslimCalendarEntity, BinarySensorEntity):
    """On during a sacred night, from Maghrib of the eve to Fajr.

    Laylat al-Qadr, Laylat al-Bara'a, al-Isra wal-Miraj, the last ten nights
    of Ramadan and, if enabled, their odd nights. ``name`` is the English
    name of the night (as in the events sensor).
    """

    _attr_icon = "mdi:weather-night"

    def __init__(self, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "sacred_night", "sacred_night")

    @property
    def is_on(self) -> bool:
        """Return True during a sacred night."""
        return self.coordinator.data["sacred_night"] is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The night now, and every night of today and tonight."""
        data = self.coordinator.data
        night = data["sacred_night"] or {}
        return {
            "name": night.get("name"),
            "arabic": night.get("arabic"),
            "start": night["start"].isoformat() if night else None,
            "end": night["end"].isoformat() if night else None,
            "nights": [
                {"name": n["name"], "start": n["start"].isoformat(), "end": n["end"].isoformat()}
                for n in data["sacred_nights"]
            ],
        }


def _reason(fast: dict[str, Any]) -> str | None:
    return fast["forbidden_reason"] or fast["disliked_reason"]


def _kind(fast: dict[str, Any]) -> str | None:
    if fast["forbidden"]:
        return "haram"
    return "makruh" if fast["disliked"] else None
