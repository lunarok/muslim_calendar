"""Muslim Calendar: prayer times, Hijri calendar, Islamic events and Qibla.

100% local calculation. The Lovelace card ships with the integration and is
loaded automatically.
"""

from __future__ import annotations

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONF_HIJRI_DAY_START,
    CONF_LEGACY_IDS,
    CONF_LOCATION,
    CONF_METHOD,
    DAY_START_MIDNIGHT,
    DOMAIN,
    LOCATION_CUSTOM,
)
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .frontend import async_register_frontend
from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.CALENDAR, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the card in the frontend and register the actions."""
    await async_register_frontend(hass)
    async_setup_services(hass)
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
    """Migrate an entry of version 1.1, 1.2 or 1.3.

    1.1 -> 1.2. Up to 2.0.10 the options form saved its values in ``entry.options`` but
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
    if entry.minor_version < 3:
        _migrate_to_1_3(hass, entry)
    if entry.minor_version < 4:
        _migrate_to_1_4(hass, entry)
    return True


def _migrate_to_1_3(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
    """1.2 -> 1.3 (version 2.3).

    - The entry that owns the unique IDs of version 2.0 keeps them, with its
      device: nothing changes for its entities. Any other entry (a second
      one could not create its entities: the IDs were taken) gets IDs and a
      device of its own.
    - The Hijri day keeps starting at midnight, as before; new entries
      start it at Maghrib. It can be changed in the options.
    """
    registry = er.async_get(hass)
    owner = None
    if entity_id := registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}_next_prayer"):
        owner = registry.async_get(entity_id).config_entry_id
    entries = hass.config_entries.async_entries(DOMAIN)
    legacy = owner == entry.entry_id or (
        owner is None and bool(entries) and entries[0].entry_id == entry.entry_id
    )
    if not legacy:
        # Leave the device shared with the first entry.
        location = entry.data.get(CONF_LOCATION, LOCATION_CUSTOM)
        devices = dr.async_get(hass)
        device = devices.async_get_device(identifiers={(DOMAIN, f"{DOMAIN}_{location}")})
        if device and entry.entry_id in device.config_entries:
            devices.async_update_device(device.id, remove_config_entry_id=entry.entry_id)
    data = {**entry.data, CONF_LEGACY_IDS: legacy}
    data.setdefault(CONF_HIJRI_DAY_START, DAY_START_MIDNIGHT)
    hass.config_entries.async_update_entry(entry, data=data, minor_version=3)
    _LOGGER.info(
        "Muslim Calendar: entry %s migrated to 1.3 (%s unique IDs)",
        entry.title,
        "kept" if legacy else "per entry",
    )


def _migrate_to_1_4(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
    """1.3 -> 1.4 (version 2.4).

    - ``koc`` was the same method as ``kuwait``: the times don't change.
    - The 0/1 sensor ``makruh_ibadah``, replaced in 2.3 by the binary sensor
      ``makruh_time``, is removed, with its notice in Repairs.
    """
    data, options = dict(entry.data), dict(entry.options)
    for config in (data, options):
        if config.get(CONF_METHOD) == "koc":
            config[CONF_METHOD] = "kuwait"
    registry = er.async_get(hass)
    prefix = DOMAIN if data.get(CONF_LEGACY_IDS) else entry.entry_id
    if entity_id := registry.async_get_entity_id(
        "sensor", DOMAIN, f"{prefix}_makruh_ibadah"
    ):
        registry.async_remove(entity_id)
        _LOGGER.info(
            "Muslim Calendar: %s removed, use the binary sensor of makruh times", entity_id
        )
    ir.async_delete_issue(hass, DOMAIN, f"deprecated_makruh_sensor_{entry.entry_id}")
    hass.config_entries.async_update_entry(
        entry, data=data, options=options, minor_version=4
    )
