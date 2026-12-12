"""Config flow of Muslim Calendar.

The first form and the options form are the same: location, calculation
method, then three folded sections (prayer adjustments, iqamah delays,
makruh slots). The keys stored are those of version 2.0, flattened.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers.selector import (
    LocationSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    ASR_MADHABS,
    CALC_METHODS,
    CONF_ASR_MADHAB,
    CONF_FAJR_ANGLE,
    CONF_GHURUB_OFFSET,
    CONF_HIGH_LATITUDE_RULE,
    CONF_HIJRI_DAY_START,
    CONF_HIJRI_OFFSET,
    CONF_IMSAK_OFFSET,
    CONF_ISHA_ANGLE,
    CONF_ISTIWA_OFFSET,
    CONF_LAT,
    CONF_LOCATION,
    CONF_LON,
    CONF_METHOD,
    CONF_NAMES_LANGUAGE,
    CONF_TULU_OFFSET,
    DEFAULT_ADJUST,
    DEFAULT_ANGLE,
    DEFAULT_GHURUB,
    DEFAULT_HIGH_LATITUDE_RULE,
    DEFAULT_HIJRI_DAY_START,
    DEFAULT_IMSAK,
    DEFAULT_IQAMAH,
    DEFAULT_ISTIWA,
    DEFAULT_METHOD,
    DEFAULT_TULU,
    DOMAIN,
    HIGH_LATITUDE_RULES,
    HIJRI_DAY_STARTS,
    LOCATION_CUSTOM,
    MADHAB_SHAFI,
    METHOD_CUSTOM,
    PRAYERS,
    adjust_key,
    iqamah_key,
)
from .coordinator import entry_config
from .names import DEFAULT_NAMES_LANGUAGE, NAMES_LANGUAGES

CONF_COORDINATES = "coordinates"
SECTION_ADJUSTMENTS = "adjustments"
SECTION_IQAMAH = "iqamah"
SECTION_MAKRUH = "makruh"
SECTIONS = (SECTION_ADJUSTMENTS, SECTION_IQAMAH, SECTION_MAKRUH)


def _coords(state) -> tuple[float, float] | None:
    lat = state.attributes.get("latitude")
    lon = state.attributes.get("longitude")
    if lat is None or lon is None:
        return None
    return float(lat), float(lon)


def location_options(hass: HomeAssistant) -> list[SelectOptionDict]:
    """Home, the people and the trackers that have coordinates, then custom."""
    options: list[SelectOptionDict] = []
    for domain in ("zone", "person", "device_tracker"):
        for state in sorted(hass.states.async_all(domain), key=lambda s: s.entity_id):
            if domain == "zone" and state.entity_id != "zone.home":
                continue
            if _coords(state) is not None:
                options.append(SelectOptionDict(value=state.entity_id, label=state.name))
    options.append(SelectOptionDict(value=LOCATION_CUSTOM, label=LOCATION_CUSTOM))
    return options


def _minutes(low: int, high: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=low, max=high, step=1, mode=NumberSelectorMode.BOX, unit_of_measurement="min"
        )
    )


def _angle() -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=0, max=30, step=0.1, mode=NumberSelectorMode.BOX, unit_of_measurement="°")
    )


def build_schema(hass: HomeAssistant, config: dict[str, Any]) -> vol.Schema:
    """The form, filled with ``config``."""
    options = location_options(hass)
    location = config.get(CONF_LOCATION, "zone.home")
    if location not in {o["value"] for o in options}:
        location = LOCATION_CUSTOM
    lat = config.get(CONF_LAT, hass.config.latitude)
    # Entries of version 2.0 had English names; new ones follow Home Assistant.
    ha_lang = (hass.config.language or "").split("-")[0]
    names_language = config.get(
        CONF_NAMES_LANGUAGE,
        DEFAULT_NAMES_LANGUAGE
        if CONF_METHOD in config or ha_lang not in NAMES_LANGUAGES
        else ha_lang,
    )
    lon = config.get(CONF_LON, hass.config.longitude)

    adjustments = {
        vol.Required(adjust_key(p), default=int(config.get(adjust_key(p), DEFAULT_ADJUST))): _minutes(-60, 60)
        for p in PRAYERS
    }
    adjustments[
        vol.Required(CONF_HIJRI_OFFSET, default=int(config.get(CONF_HIJRI_OFFSET, 0)))
    ] = NumberSelector(NumberSelectorConfig(min=-2, max=2, step=1, mode=NumberSelectorMode.BOX))
    adjustments[
        vol.Required(
            CONF_HIJRI_DAY_START,
            default=config.get(CONF_HIJRI_DAY_START, DEFAULT_HIJRI_DAY_START),
        )
    ] = SelectSelector(
        SelectSelectorConfig(
            options=list(HIJRI_DAY_STARTS),
            translation_key=CONF_HIJRI_DAY_START,
            mode=SelectSelectorMode.LIST,
        )
    )
    adjustments[
        vol.Required(CONF_IMSAK_OFFSET, default=int(config.get(CONF_IMSAK_OFFSET, DEFAULT_IMSAK)))
    ] = _minutes(0, 60)
    iqamah = {
        vol.Required(iqamah_key(p), default=int(config.get(iqamah_key(p), DEFAULT_IQAMAH[p]))): _minutes(0, 120)
        for p in PRAYERS
    }
    makruh = {
        vol.Required(CONF_TULU_OFFSET, default=int(config.get(CONF_TULU_OFFSET, DEFAULT_TULU))): _minutes(0, 60),
        vol.Required(CONF_ISTIWA_OFFSET, default=int(config.get(CONF_ISTIWA_OFFSET, DEFAULT_ISTIWA))): _minutes(0, 60),
        vol.Required(CONF_GHURUB_OFFSET, default=int(config.get(CONF_GHURUB_OFFSET, DEFAULT_GHURUB))): _minutes(0, 60),
    }
    return vol.Schema(
        {
            vol.Required(CONF_LOCATION, default=location): SelectSelector(
                SelectSelectorConfig(options=options, translation_key=CONF_LOCATION)
            ),
            vol.Required(
                CONF_COORDINATES, default={"latitude": lat, "longitude": lon}
            ): LocationSelector(),
            vol.Required(CONF_METHOD, default=config.get(CONF_METHOD, DEFAULT_METHOD)): SelectSelector(
                SelectSelectorConfig(options=list(CALC_METHODS), translation_key=CONF_METHOD)
            ),
            vol.Required(CONF_ASR_MADHAB, default=config.get(CONF_ASR_MADHAB, MADHAB_SHAFI)): SelectSelector(
                SelectSelectorConfig(
                    options=list(ASR_MADHABS),
                    translation_key=CONF_ASR_MADHAB,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_HIGH_LATITUDE_RULE,
                default=config.get(CONF_HIGH_LATITUDE_RULE, DEFAULT_HIGH_LATITUDE_RULE),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(HIGH_LATITUDE_RULES),
                    translation_key=CONF_HIGH_LATITUDE_RULE,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(CONF_NAMES_LANGUAGE, default=names_language): SelectSelector(
                SelectSelectorConfig(
                    options=list(NAMES_LANGUAGES), translation_key=CONF_NAMES_LANGUAGE
                )
            ),
            vol.Required(CONF_FAJR_ANGLE, default=float(config.get(CONF_FAJR_ANGLE, DEFAULT_ANGLE))): _angle(),
            vol.Required(CONF_ISHA_ANGLE, default=float(config.get(CONF_ISHA_ANGLE, DEFAULT_ANGLE))): _angle(),
            vol.Required(SECTION_ADJUSTMENTS): section(vol.Schema(adjustments), {"collapsed": True}),
            vol.Required(SECTION_IQAMAH): section(vol.Schema(iqamah), {"collapsed": True}),
            vol.Required(SECTION_MAKRUH): section(vol.Schema(makruh), {"collapsed": True}),
        }
    )


def parse_input(
    hass: HomeAssistant, user_input: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, str]]:
    """Flatten the form into the stored keys, or return errors."""
    data: dict[str, Any] = {}
    errors: dict[str, str] = {}
    location = user_input[CONF_LOCATION]
    if location == LOCATION_CUSTOM:
        coords = user_input[CONF_COORDINATES]
        lat, lon = float(coords["latitude"]), float(coords["longitude"])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            errors[CONF_COORDINATES] = "invalid_location"
    else:
        state = hass.states.get(location)
        found = _coords(state) if state else None
        if found is None:
            errors[CONF_LOCATION] = "location_not_available"
            lat = lon = 0.0
        else:
            lat, lon = found
    data[CONF_LOCATION] = location
    data[CONF_LAT] = lat
    data[CONF_LON] = lon
    data[CONF_METHOD] = user_input[CONF_METHOD]
    data[CONF_ASR_MADHAB] = user_input[CONF_ASR_MADHAB]
    data[CONF_HIGH_LATITUDE_RULE] = user_input.get(
        CONF_HIGH_LATITUDE_RULE, DEFAULT_HIGH_LATITUDE_RULE
    )
    data[CONF_NAMES_LANGUAGE] = user_input[CONF_NAMES_LANGUAGE]
    if user_input[CONF_METHOD] == METHOD_CUSTOM:
        data[CONF_FAJR_ANGLE] = float(user_input[CONF_FAJR_ANGLE])
        data[CONF_ISHA_ANGLE] = float(user_input[CONF_ISHA_ANGLE])
    for name in SECTIONS:
        for key, value in user_input.get(name, {}).items():
            data[key] = value if key == CONF_HIJRI_DAY_START else int(value)
    return data, errors


def _title(hass: HomeAssistant, data: dict[str, Any]) -> str:
    state = hass.states.get(data[CONF_LOCATION])
    where = state.name if state else f"{data[CONF_LAT]:.3f}, {data[CONF_LON]:.3f}"
    return f"Muslim Calendar ({where})"


class MuslimCalendarConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a location."""

    VERSION = 1
    MINOR_VERSION = 4

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Location, method and settings."""
        errors: dict[str, str] = {}
        config: dict[str, Any] = {}
        if user_input is not None:
            data, errors = parse_input(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title=_title(self.hass, data), data=data)
            config = data
        return self.async_show_form(
            step_id="user", data_schema=build_schema(self.hass, config), errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Options: the same form."""
        return MuslimCalendarOptionsFlow()


class MuslimCalendarOptionsFlow(OptionsFlow):
    """Change the settings of a location; the entry reloads to apply them."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The form, filled with the current settings."""
        errors: dict[str, str] = {}
        config = entry_config(self.config_entry)
        if user_input is not None:
            data, errors = parse_input(self.hass, user_input)
            if not errors:
                return self.async_create_entry(data=data)
            config = {**config, **data}
        return self.async_show_form(
            step_id="init", data_schema=build_schema(self.hass, config), errors=errors
        )
