"""Binary sensors of Muslim Calendar: makruh times."""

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
    """Set up the binary sensors."""
    async_add_entities([MakruhTimeSensor(entry.runtime_data)])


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
