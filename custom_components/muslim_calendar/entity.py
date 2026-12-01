"""Base entity of Muslim Calendar."""

from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MuslimCalendarCoordinator


class MuslimCalendarEntity(CoordinatorEntity[MuslimCalendarCoordinator]):
    """An entity of the Muslim Calendar device.

    Names come from the translation files (``entity.<platform>.<key>``), in the
    language of Home Assistant. Unique IDs are those of version 2.0, so
    existing entity IDs, automations and dashboards are kept.
    """

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: MuslimCalendarCoordinator, key: str, unique_id: str
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_translation_key = key
        self._attr_unique_id = f"{DOMAIN}_{unique_id}"
        self._attr_device_info = coordinator.device_info
