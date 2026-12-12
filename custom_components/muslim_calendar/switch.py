"""Switches of the calls of Muslim Calendar: one per prayer and location.

- Adhan (2.7): Fajr... Isha and Jumu'a (off by default: Dhuhr already
  plays on Fridays);
- Iqamah (2.7.1): Fajr... Isha, on by default; they only play when the
  location has a call for the iqamah.

A switch that is off plays nothing; the prayer event says whether it is on
(``adhan_enabled``, ``iqamah_enabled``), for automations. So the adhan of
Fajr can be turned off from a dashboard or an automation (guests,
holidays...).
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_OFF, STATE_ON, EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import ADHAN_PRAYERS, KIND_ADHAN, KIND_IQAMAH, PRAYERS
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the switches of each location."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [
                *(CallSwitch(coordinator, KIND_ADHAN, prayer) for prayer in ADHAN_PRAYERS),
                *(CallSwitch(coordinator, KIND_IQAMAH, prayer) for prayer in PRAYERS),
            ],
            config_subentry_id=subentry_id,
        )


class CallSwitch(MuslimCalendarEntity, SwitchEntity, RestoreEntity):
    """Whether the adhan (or the call at the iqamah) of a prayer is played."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: MuslimCalendarCoordinator, kind: str, prayer: str
    ) -> None:
        """Initialize."""
        # "adhan_fajr" (2.7), "iqamah_call_fajr" (2.7.1).
        key = f"adhan_{prayer}" if kind == KIND_ADHAN else f"iqamah_call_{prayer}"
        super().__init__(coordinator, key, key)
        self._prayer = prayer
        self._switches = (
            coordinator.adhan_enabled if kind == KIND_ADHAN else coordinator.iqamah_enabled
        )

    @property
    def is_on(self) -> bool:
        """Whether the call of the prayer is enabled."""
        return self._switches[self._prayer]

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
            self._switches[self._prayer] = last.state == STATE_ON

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the call."""
        self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable the call."""
        self._set(False)

    @callback
    def _set(self, value: bool) -> None:
        self._switches[self._prayer] = value
        self.async_write_ha_state()
