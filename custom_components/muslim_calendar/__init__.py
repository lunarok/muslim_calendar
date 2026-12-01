"""Muslim Calendar: prayer times, Hijri calendar, Islamic events and Qibla.

100% local calculation. The Lovelace card ships with the integration and is
loaded automatically.
"""

from __future__ import annotations

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .frontend import async_register_frontend

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the card in the frontend."""
    await async_register_frontend(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Set up Muslim Calendar from a config entry."""
    coordinator = MuslimCalendarCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    coordinator.async_start_clock()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_reload(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
    """Apply new options."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_migrate_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Migrate an entry of version 1.1.

    Up to 2.0.10 the options form saved its values in ``entry.options`` but
    they were never read: the times came from ``entry.data``. Now options
    win over data. To keep the times users have today, the stale options
    are cleared: settings changed in that form must be entered again.
    """
    if entry.version > 1:
        return False
    if entry.minor_version < 2:
        if entry.options:
            _LOGGER.warning(
                "Muslim Calendar: options saved by a previous version were never "
                "applied and are cleared; change them again in the options if needed"
            )
        hass.config_entries.async_update_entry(entry, options={}, minor_version=2)
    return True
