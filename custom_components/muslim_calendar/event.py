"""Event entities of Muslim Calendar: the adhan and the iqamah of each prayer.

They fire with the bus event ``muslim_calendar_prayer``. In an automation,
the trigger is a change of state of ``event.<location>_adhan`` with the
attribute ``event_type`` (``fajr``... ``isha``, ``jumua`` on Fridays).
Since 2.7 an adhan has the attribute ``adhan_enabled`` (2.7.1: an iqamah
``iqamah_enabled``): the state of the switch of its prayer.
"""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    ATTR_ADHAN_ENABLED,
    ATTR_IQAMAH_ENABLED,
    JUMUA,
    KIND_ADHAN,
    KIND_IQAMAH,
    PRAYERS,
)
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the event entities of each location."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [
                PrayerEvent(coordinator, KIND_ADHAN, [*PRAYERS, JUMUA]),
                PrayerEvent(coordinator, KIND_IQAMAH, list(PRAYERS)),
            ],
            config_subentry_id=subentry_id,
        )


class PrayerEvent(MuslimCalendarEntity, EventEntity):
    """Fires at the adhan (or the iqamah) of each prayer."""

    def __init__(
        self, coordinator: MuslimCalendarCoordinator, kind: str, event_types: list[str]
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, kind, f"{kind}_event")
        self._kind = kind
        self._attr_event_types = event_types
        self._attr_icon = "mdi:bullhorn-outline" if kind == KIND_ADHAN else "mdi:account-group"

    async def async_added_to_hass(self) -> None:
        """Listen to the prayers of the coordinator."""
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_add_prayer_listener(self._on_prayer))

    @callback
    def _handle_coordinator_update(self) -> None:
        """The state only changes when a prayer fires."""

    @callback
    def _on_prayer(self, prayer: str, kind: str, at: datetime) -> None:
        if kind != self._kind or prayer not in self._attr_event_types:
            return
        # The switch of the call of the prayer (2.7, iqamah 2.7.1).
        key = ATTR_ADHAN_ENABLED if kind == KIND_ADHAN else ATTR_IQAMAH_ENABLED
        data: dict[str, object] = {
            "time": at.isoformat(),
            key: self.coordinator.call_enabled(prayer, kind),
        }
        self._trigger_event(prayer, data)
        self.async_write_ha_state()
