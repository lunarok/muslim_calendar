"""Adhan switches of Muslim Calendar (2.7): one per prayer and location.

They don't play anything: the adhan event says whether the switch of its
prayer is on (``adhan_enabled``), and the adhan blueprint (or any
automation) plays the adhan only then. So the adhan of Fajr can be turned
off from a dashboard or an automation (guests, holidays...).
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_OFF, STATE_ON, EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import ADHAN_PRAYERS
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the adhan switches of each location."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [AdhanSwitch(coordinator, prayer) for prayer in ADHAN_PRAYERS],
            config_subentry_id=subentry_id,
        )


class AdhanSwitch(MuslimCalendarEntity, SwitchEntity, RestoreEntity):
    """Whether the adhan of a prayer is played."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: MuslimCalendarCoordinator, prayer: str) -> None:
        """Initialize."""
        super().__init__(coordinator, f"adhan_{prayer}", f"adhan_{prayer}")
        self._prayer = prayer

    @property
    def is_on(self) -> bool:
        """Whether the adhan of the prayer is enabled."""
        return self.coordinator.adhan_enabled[self._prayer]

    @property
    def icon(self) -> str:
        """Bullhorn, or muted when off."""
        return "mdi:bullhorn" if self.is_on else "mdi:volume-off"

    async def async_added_to_hass(self) -> None:
        """Restore the state of the switch."""
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None and last.state in (
            STATE_ON,
            STATE_OFF,
        ):
            self.coordinator.adhan_enabled[self._prayer] = last.state == STATE_ON

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the adhan."""
        self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable the adhan."""
        self._set(False)

    @callback
    def _set(self, value: bool) -> None:
        self.coordinator.adhan_enabled[self._prayer] = value
        self.async_write_ha_state()
