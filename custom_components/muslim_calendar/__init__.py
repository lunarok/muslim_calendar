"""Muslim Calendar: prayer times, Hijri calendar, Islamic events and Qibla.

100% local calculation. The Lovelace card ships with the integration and is
loaded automatically.

Since 2.5 there is a single entry: its options hold the shared settings
(Hijri calendar, names, additional events) and each location ("Home", a
person who travels...) is a subentry with its own device and entities.
Since 3.0 the actions at a prayer are subentries too ("Add prayer action").
"""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.typing import ConfigType

from .assist import async_register_intents, async_update_sentences
from .const import (
    CONF_ASSIST_SENTENCES,
    CONF_DEVICE_IDENTIFIER,
    CONF_EXTRA_EVENTS,
    CONF_HIJRI_DAY_START,
    CONF_HIJRI_OFFSET,
    CONF_LEGACY_IDS,
    CONF_LOCATION,
    CONF_MAKRUH_FASTS,
    CONF_METHOD,
    CONF_MONTH_STARTS,
    CONF_NAMES_LANGUAGE,
    CONF_RULE_LOCATION,
    CONF_UNIQUE_ID_PREFIX,
    DAY_START_MIDNIGHT,
    DEFAULT_ASSIST_SENTENCES,
    DEFAULT_TITLE,
    DOMAIN,
    LOCATION_CUSTOM,
    SUBENTRY_ACTION,
    SUBENTRY_LOCATION,
)
from .coordinator import (
    MuslimCalendarConfigEntry,
    MuslimCalendarCoordinator,
    entry_config,
)
from .frontend import async_register_frontend
from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.CALENDAR,
    Platform.EVENT,
    Platform.SENSOR,
    Platform.SWITCH,
]

# Version of the entry since 2.5 (one entry, subentries).
VERSION = 2
MINOR_VERSION = 1
# Settings shared by the locations, moved to the options of the entry.
SHARED_KEYS = (
    CONF_NAMES_LANGUAGE,
    CONF_HIJRI_OFFSET,
    CONF_HIJRI_DAY_START,
    CONF_EXTRA_EVENTS,
    CONF_MAKRUH_FASTS,
)
# Internal keys of an entry of 2.4 that don't go into the location.
_ENTRY_ONLY_KEYS = (*SHARED_KEYS, CONF_MONTH_STARTS, CONF_LEGACY_IDS)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the card in the frontend and register the actions."""
    await async_register_frontend(hass)
    async_setup_services(hass)
    async_register_intents(hass)
    await async_merge_entries(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Set up Muslim Calendar: one coordinator per location."""
    coordinators: dict[str, MuslimCalendarCoordinator] = {}
    for subentry in entry.subentries.values():
        if subentry.subentry_type != SUBENTRY_LOCATION:
            continue
        coordinator = MuslimCalendarCoordinator(hass, entry, subentry)
        await coordinator.async_config_entry_first_refresh()
        coordinators[subentry.subentry_id] = coordinator
    entry.runtime_data = coordinators
    # Actions at a prayer (3.0): each rule follows a location.
    rules: dict[str, list[ConfigSubentry]] = {}
    for subentry in entry.subentries.values():
        if subentry.subentry_type != SUBENTRY_ACTION:
            continue
        location_id = subentry.data.get(CONF_RULE_LOCATION)
        if location_id not in coordinators:
            _LOGGER.warning(
                "Muslim Calendar: the location of the action %s was removed: "
                "it does not run until another location is chosen",
                subentry.title,
            )
            continue
        rules.setdefault(location_id, []).append(subentry)
    for subentry_id, coordinator in coordinators.items():
        await coordinator.automations.async_setup(rules.get(subentry_id, []))
    # The clock starts now: nothing runs for a prayer that passed before.
    for coordinator in coordinators.values():
        coordinator.async_start_clock()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    # Sentences of the local Assist agent (2.7).
    entry.async_create_task(
        hass,
        async_update_sentences(
            hass,
            bool(entry_config(entry).get(CONF_ASSIST_SENTENCES, DEFAULT_ASSIST_SENTENCES)),
        ),
        f"{DOMAIN} Assist sentences",
    )
    return True


async def _async_reload(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
    """Apply new options."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> None:
    """Remove the Assist sentences written by the integration.

    An entry of 2.4 merged into another one is removed too: the sentences
    stay as long as an entry remains.
    """
    if not any(
        other.entry_id != entry.entry_id
        for other in hass.config_entries.async_entries(DOMAIN)
    ):
        await async_update_sentences(hass, False)


async def async_migrate_entry(hass: HomeAssistant, entry: MuslimCalendarConfigEntry) -> bool:
    """Entries of version 1 are merged when the integration starts.

    One added later (restored from a backup) is merged here; if it goes into
    another entry, it is set up without location, then removed.
    """
    if entry.version == 1:
        await async_merge_entries(hass, locked=entry)
        return True
    return entry.version == VERSION and entry.minor_version <= MINOR_VERSION


async def async_merge_entries(
    hass: HomeAssistant, locked: ConfigEntry | None = None
) -> None:
    """1.x -> 2.1 (version 2.5): one entry, one subentry per location.

    Each entry of 2.4 becomes a location of the first one, with its title,
    its settings, its device and its entities: unique IDs and entity IDs
    don't change. The shared settings (Hijri calendar, names) are those of
    the first entry; corrections of month starts are merged.
    """
    # Enabled entries first: the first one is kept.
    entries = sorted(
        hass.config_entries.async_entries(DOMAIN),
        key=lambda e: (e.version == 1, e.disabled_by is not None),
    )
    old = [entry for entry in entries if entry.version == 1]
    if not old:
        return
    for entry in old:
        _migrate_v1(hass, entry)
    parent = entries[0]
    # Corrections of month starts of every entry; those of the first win.
    month_starts: dict[str, str] = {}
    for entry in reversed(entries):
        month_starts.update(entry.data.get(CONF_MONTH_STARTS, {}))
    shared = {
        key: value
        for key, value in entry_config(parent).items()
        if key in SHARED_KEYS
    }
    all_disabled = all(entry.disabled_by is not None for entry in old)

    for entry in old:
        config = entry_config(entry)
        legacy = bool(entry.data.get(CONF_LEGACY_IDS))
        location = entry.data.get(CONF_LOCATION, LOCATION_CUSTOM)
        device_identifier = f"{DOMAIN}_{location}" if legacy else entry.entry_id
        subentry = ConfigSubentry(
            data={
                **{k: v for k, v in config.items() if k not in _ENTRY_ONLY_KEYS},
                CONF_UNIQUE_ID_PREFIX: DOMAIN if legacy else entry.entry_id,
                CONF_DEVICE_IDENTIFIER: device_identifier,
            },
            subentry_type=SUBENTRY_LOCATION,
            title=entry.title,
            unique_id=None,
        )
        hass.config_entries.async_add_subentry(parent, subentry)
        _move_registry_entries(
            hass, entry, parent, subentry, device_identifier, all_disabled
        )
        if entry.entry_id == parent.entry_id:
            pass
        elif locked is not None and entry.entry_id == locked.entry_id:
            # Its setup is in progress: remove it once it is done.
            hass.async_create_task(hass.config_entries.async_remove(entry.entry_id))
        else:
            await hass.config_entries.async_remove(entry.entry_id)
        _LOGGER.info(
            "Muslim Calendar: entry %s is now a location of the entry %s",
            entry.title,
            DEFAULT_TITLE,
        )

    if parent.version == 1:
        hass.config_entries.async_update_entry(
            parent,
            title=DEFAULT_TITLE,
            data={CONF_MONTH_STARTS: month_starts} if month_starts else {},
            options=shared,
            version=VERSION,
            minor_version=MINOR_VERSION,
        )
    elif month_starts != dict(parent.data.get(CONF_MONTH_STARTS, {})):
        hass.config_entries.async_update_entry(
            parent, data={**parent.data, CONF_MONTH_STARTS: month_starts}
        )


def _move_registry_entries(
    hass: HomeAssistant,
    entry: ConfigEntry,
    parent: ConfigEntry,
    subentry: ConfigSubentry,
    device_identifier: str,
    all_disabled: bool,
) -> None:
    """Attach the entities and the device of an entry to a location of ``parent``."""
    entity_registry = er.async_get(hass)
    device_registry = dr.async_get(hass)
    device = device_registry.async_get_device(identifiers={(DOMAIN, device_identifier)})
    for entity in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        disabled_by = entity.disabled_by
        # The registries enable what was disabled with its entry when it
        # moves to an enabled entry: keep it disabled, by the user.
        if disabled_by is er.RegistryEntryDisabler.CONFIG_ENTRY and not all_disabled:
            disabled_by = er.RegistryEntryDisabler.USER
        entity_registry.async_update_entity(
            entity.entity_id,
            config_entry_id=parent.entry_id,
            config_subentry_id=subentry.subentry_id,
            disabled_by=disabled_by,
        )
    if device is None:
        return
    disabled_by = device.disabled_by
    if disabled_by is dr.DeviceEntryDisabler.CONFIG_ENTRY and not all_disabled:
        disabled_by = dr.DeviceEntryDisabler.USER
    device_registry.async_update_device(
        device.id,
        disabled_by=disabled_by,
        add_config_entry_id=parent.entry_id,
        add_config_subentry_id=subentry.subentry_id,
    )
    if entry.entry_id != parent.entry_id:
        device_registry.async_update_device(device.id, remove_config_entry_id=entry.entry_id)
    else:
        device_registry.async_update_device(
            device.id,
            remove_config_entry_id=entry.entry_id,
            remove_config_subentry_id=None,
        )


def _migrate_v1(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Migrations of version 1, up to 1.4 (version 2.4).

    1.1 -> 1.2. Up to 2.0.10 the options form saved its values in ``entry.options`` but
    they were never read: the times came from ``entry.data``. Now options
    win over data. To keep the times users have today, the stale options
    are cleared: settings changed in that form must be entered again.
    """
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
