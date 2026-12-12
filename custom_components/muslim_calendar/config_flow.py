"""Config flow of Muslim Calendar.

Since 2.5 there is a single entry. Its first form and its options hold the
shared settings (names, Hijri calendar, additional events). Each location
is a subentry ("Add location"), with its own form: location, calculation
method, then three folded sections (prayer adjustments, iqamah delays,
makruh slots) and, since 2.7, the adhan (players, media, volume); since
3.0, the notification. The keys stored are those of version 2.0, flattened.
Since 3.0 an action at a prayer is a subentry too ("Add prayer action").
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryData,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import (
    ActionSelector,
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    LocationSelector,
    MediaSelector,
    MediaSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TemplateSelector,
    TextSelector,
    TimeSelector,
)

from .adhan import media_list
from .const import (
    ADHAN_PRAYERS,
    ASR_MADHABS,
    CALC_METHODS,
    CONF_ADHAN_MEDIA,
    CONF_ADHAN_PAUSE_PLAYERS,
    CONF_ADHAN_PLAYERS,
    CONF_ADHAN_RESUME,
    CONF_ADHAN_VOLUME,
    CONF_ASR_MADHAB,
    CONF_ASSIST_SENTENCES,
    CONF_EXTRA_EVENTS,
    CONF_FAJR_ANGLE,
    CONF_GHURUB_OFFSET,
    CONF_HIGH_LATITUDE_RULE,
    CONF_HIJRI_DAY_START,
    CONF_HIJRI_OFFSET,
    CONF_IMSAK_OFFSET,
    CONF_IQAMAH_MEDIA,
    CONF_ISHA_ANGLE,
    CONF_ISTIWA_OFFSET,
    CONF_JUMUA_TIME,
    CONF_LAT,
    CONF_LOCATION,
    CONF_LON,
    CONF_MAKRUH_FASTS,
    CONF_METHOD,
    CONF_NAME,
    CONF_NAMES_LANGUAGE,
    CONF_NOTIFY_ACTION,
    CONF_NOTIFY_CALLS,
    CONF_NOTIFY_DAILY_MESSAGE,
    CONF_NOTIFY_DAILY_TIME,
    CONF_NOTIFY_ENTITIES,
    CONF_NOTIFY_IQAMAH_MESSAGE,
    CONF_NOTIFY_LOCAL_NAMES,
    CONF_NOTIFY_MESSAGE,
    CONF_NOTIFY_ONLY_IF_ENABLED,
    CONF_NOTIFY_REMINDER,
    CONF_NOTIFY_REMINDER_MESSAGE,
    CONF_RULE_ACTIONS,
    CONF_RULE_LOCATION,
    CONF_RULE_MOMENT,
    CONF_RULE_OFFSET,
    CONF_RULE_ONLY_IF_ENABLED,
    CONF_RULE_PRAYER,
    CONF_TULU_OFFSET,
    DEFAULT_ADHAN_RESUME,
    DEFAULT_ADHAN_VOLUME,
    DEFAULT_ADJUST,
    DEFAULT_ANGLE,
    DEFAULT_ASSIST_SENTENCES,
    DEFAULT_EXTRA_EVENTS,
    DEFAULT_GHURUB,
    DEFAULT_HIGH_LATITUDE_RULE,
    DEFAULT_HIJRI_DAY_START,
    DEFAULT_IMSAK,
    DEFAULT_IQAMAH,
    DEFAULT_ISTIWA,
    DEFAULT_MAKRUH_FASTS,
    DEFAULT_METHOD,
    DEFAULT_NOTIFY_CALLS,
    DEFAULT_NOTIFY_DAILY_MESSAGE,
    DEFAULT_NOTIFY_IQAMAH_MESSAGE,
    DEFAULT_NOTIFY_MESSAGE,
    DEFAULT_NOTIFY_ONLY_IF_ENABLED,
    DEFAULT_NOTIFY_REMINDER_MESSAGE,
    DEFAULT_RULE_OFFSET,
    DEFAULT_TITLE,
    DEFAULT_TULU,
    DOMAIN,
    EXTRA_EVENTS,
    HIGH_LATITUDE_RULES,
    HIJRI_DAY_STARTS,
    KIND_ADHAN,
    KIND_IQAMAH,
    KIND_OFFSET,
    LOCATION_CUSTOM,
    MADHAB_SHAFI,
    METHOD_CUSTOM,
    NOTIFY_CALLS,
    PRAYERS,
    RULE_MOMENTS,
    RULE_OFFSET_MAX,
    RULE_OFFSET_MIN,
    RULE_PRAYERS,
    SUBENTRY_ACTION,
    SUBENTRY_LOCATION,
    adhan_media_key,
    adjust_key,
    iqamah_key,
)
from .const import PRAYERS as FIVE_PRAYERS
from .coordinator import entry_config, parse_time
from .names import DEFAULT_NAMES_LANGUAGE, NAMES_LANGUAGES, prayer_name
from .prayer_actions import async_build_script

CONF_COORDINATES = "coordinates"
SECTION_ADJUSTMENTS = "adjustments"
SECTION_IQAMAH = "iqamah"
SECTION_MAKRUH = "makruh"
SECTIONS = (SECTION_ADJUSTMENTS, SECTION_IQAMAH, SECTION_MAKRUH)
# 2.7: players and media of the adhan; 2.7.1: one list per prayer and the
# call at the iqamah; 3.0: other players paused during the adhan.
SECTION_ADHAN = "adhan"
# 3.0: text notification at the adhan.
SECTION_NOTIFICATION = "notification"
_NOTIFY_MESSAGES = {
    CONF_NOTIFY_MESSAGE: DEFAULT_NOTIFY_MESSAGE,
    CONF_NOTIFY_IQAMAH_MESSAGE: DEFAULT_NOTIFY_IQAMAH_MESSAGE,
    CONF_NOTIFY_REMINDER_MESSAGE: DEFAULT_NOTIFY_REMINDER_MESSAGE,
    CONF_NOTIFY_DAILY_MESSAGE: DEFAULT_NOTIFY_DAILY_MESSAGE,
}
_ADHAN_MEDIA_KEYS = (
    CONF_ADHAN_MEDIA,
    *(adhan_media_key(prayer) for prayer in ADHAN_PRAYERS),
    CONF_IQAMAH_MEDIA,
)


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


def _names_language(hass: HomeAssistant, config: dict[str, Any]) -> str:
    # Entries of version 2.0 had English names; new ones follow Home Assistant.
    ha_lang = (hass.config.language or "").split("-")[0]
    return config.get(
        CONF_NAMES_LANGUAGE,
        DEFAULT_NAMES_LANGUAGE
        if CONF_HIJRI_DAY_START in config or ha_lang not in NAMES_LANGUAGES
        else ha_lang,
    )


def build_shared_schema(hass: HomeAssistant, config: dict[str, Any]) -> vol.Schema:
    """Settings shared by every location: names and Hijri calendar."""
    return vol.Schema(
        {
            vol.Required(
                CONF_NAMES_LANGUAGE, default=_names_language(hass, config)
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(NAMES_LANGUAGES), translation_key=CONF_NAMES_LANGUAGE
                )
            ),
            vol.Required(
                CONF_HIJRI_DAY_START,
                default=config.get(CONF_HIJRI_DAY_START, DEFAULT_HIJRI_DAY_START),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(HIJRI_DAY_STARTS),
                    translation_key=CONF_HIJRI_DAY_START,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_HIJRI_OFFSET, default=int(config.get(CONF_HIJRI_OFFSET, 0))
            ): NumberSelector(
                NumberSelectorConfig(min=-2, max=2, step=1, mode=NumberSelectorMode.BOX)
            ),
            vol.Required(
                CONF_EXTRA_EVENTS,
                default=list(config.get(CONF_EXTRA_EVENTS, DEFAULT_EXTRA_EVENTS)),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(EXTRA_EVENTS),
                    translation_key=CONF_EXTRA_EVENTS,
                    multiple=True,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_MAKRUH_FASTS,
                default=bool(config.get(CONF_MAKRUH_FASTS, DEFAULT_MAKRUH_FASTS)),
            ): BooleanSelector(),
            vol.Required(
                CONF_ASSIST_SENTENCES,
                default=bool(config.get(CONF_ASSIST_SENTENCES, DEFAULT_ASSIST_SENTENCES)),
            ): BooleanSelector(),
        }
    )


def parse_shared(user_input: dict[str, Any]) -> dict[str, Any]:
    """The shared settings to store."""
    return {
        CONF_NAMES_LANGUAGE: user_input[CONF_NAMES_LANGUAGE],
        CONF_HIJRI_DAY_START: user_input[CONF_HIJRI_DAY_START],
        CONF_HIJRI_OFFSET: int(user_input[CONF_HIJRI_OFFSET]),
        CONF_EXTRA_EVENTS: [e for e in EXTRA_EVENTS if e in user_input[CONF_EXTRA_EVENTS]],
        CONF_MAKRUH_FASTS: bool(user_input.get(CONF_MAKRUH_FASTS, DEFAULT_MAKRUH_FASTS)),
        CONF_ASSIST_SENTENCES: bool(
            user_input.get(CONF_ASSIST_SENTENCES, DEFAULT_ASSIST_SENTENCES)
        ),
    }


def build_schema(
    hass: HomeAssistant, config: dict[str, Any], name: str | None = None
) -> vol.Schema:
    """The form of a location, filled with ``config``."""
    options = location_options(hass)
    location = config.get(CONF_LOCATION, "zone.home")
    if location not in {o["value"] for o in options}:
        location = LOCATION_CUSTOM
    lat = config.get(CONF_LAT, hass.config.latitude)
    lon = config.get(CONF_LON, hass.config.longitude)

    adjustments = {
        vol.Required(adjust_key(p), default=int(config.get(adjust_key(p), DEFAULT_ADJUST))): _minutes(-60, 60)
        for p in PRAYERS
    }
    adjustments[
        vol.Required(CONF_IMSAK_OFFSET, default=int(config.get(CONF_IMSAK_OFFSET, DEFAULT_IMSAK)))
    ] = _minutes(0, 60)
    iqamah: dict[Any, Any] = {
        vol.Required(iqamah_key(p), default=int(config.get(iqamah_key(p), DEFAULT_IQAMAH[p]))): _minutes(0, 120)
        for p in PRAYERS
    }
    jumua = config.get(CONF_JUMUA_TIME)
    iqamah[
        vol.Optional(CONF_JUMUA_TIME, description={"suggested_value": jumua} if jumua else None)
    ] = TimeSelector()
    makruh = {
        vol.Required(CONF_TULU_OFFSET, default=int(config.get(CONF_TULU_OFFSET, DEFAULT_TULU))): _minutes(0, 60),
        vol.Required(CONF_ISTIWA_OFFSET, default=int(config.get(CONF_ISTIWA_OFFSET, DEFAULT_ISTIWA))): _minutes(0, 60),
        vol.Required(CONF_GHURUB_OFFSET, default=int(config.get(CONF_GHURUB_OFFSET, DEFAULT_GHURUB))): _minutes(0, 60),
    }
    fields: dict[Any, Any] = {}
    if name is not None:
        fields[vol.Required(CONF_NAME, default=name)] = TextSelector()
    fields.update(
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
            vol.Required(CONF_FAJR_ANGLE, default=float(config.get(CONF_FAJR_ANGLE, DEFAULT_ANGLE))): _angle(),
            vol.Required(CONF_ISHA_ANGLE, default=float(config.get(CONF_ISHA_ANGLE, DEFAULT_ANGLE))): _angle(),
            vol.Required(SECTION_ADJUSTMENTS): section(vol.Schema(adjustments), {"collapsed": True}),
            vol.Required(SECTION_IQAMAH): section(vol.Schema(iqamah), {"collapsed": True}),
            vol.Required(SECTION_MAKRUH): section(vol.Schema(makruh), {"collapsed": True}),
            vol.Required(SECTION_ADHAN): section(
                vol.Schema(_adhan_fields(config)), {"collapsed": True}
            ),
            vol.Required(SECTION_NOTIFICATION): section(
                vol.Schema(_notification_fields(config)), {"collapsed": True}
            ),
        }
    )
    return vol.Schema(fields)


def _suggested(config: dict[str, Any], key: str) -> dict[str, Any] | None:
    value = config.get(key)
    return {"suggested_value": value} if value else None


def _notification_fields(config: dict[str, Any]) -> dict[Any, Any]:
    """Where, when and what to notify (3.0)."""
    fields: dict[Any, Any] = {
        vol.Optional(
            CONF_NOTIFY_ENTITIES, description=_suggested(config, CONF_NOTIFY_ENTITIES)
        ): EntitySelector(EntitySelectorConfig(domain="notify", multiple=True)),
        vol.Optional(
            CONF_NOTIFY_ACTION, description=_suggested(config, CONF_NOTIFY_ACTION)
        ): ActionSelector(),
        vol.Required(
            CONF_NOTIFY_CALLS,
            default=list(config.get(CONF_NOTIFY_CALLS, DEFAULT_NOTIFY_CALLS)),
        ): SelectSelector(
            SelectSelectorConfig(
                options=list(NOTIFY_CALLS),
                translation_key=CONF_NOTIFY_CALLS,
                multiple=True,
                mode=SelectSelectorMode.LIST,
            )
        ),
        vol.Required(
            CONF_NOTIFY_ONLY_IF_ENABLED,
            default=bool(
                config.get(CONF_NOTIFY_ONLY_IF_ENABLED, DEFAULT_NOTIFY_ONLY_IF_ENABLED)
            ),
        ): BooleanSelector(),
        vol.Required(
            CONF_NOTIFY_LOCAL_NAMES, default=bool(config.get(CONF_NOTIFY_LOCAL_NAMES, False))
        ): BooleanSelector(),
        vol.Required(
            CONF_NOTIFY_MESSAGE,
            default=config.get(CONF_NOTIFY_MESSAGE) or DEFAULT_NOTIFY_MESSAGE,
        ): TemplateSelector(),
        vol.Required(
            CONF_NOTIFY_IQAMAH_MESSAGE,
            default=config.get(CONF_NOTIFY_IQAMAH_MESSAGE) or DEFAULT_NOTIFY_IQAMAH_MESSAGE,
        ): TemplateSelector(),
        vol.Required(
            CONF_NOTIFY_REMINDER, default=int(config.get(CONF_NOTIFY_REMINDER) or 0)
        ): _minutes(0, 120),
        vol.Required(
            CONF_NOTIFY_REMINDER_MESSAGE,
            default=config.get(CONF_NOTIFY_REMINDER_MESSAGE)
            or DEFAULT_NOTIFY_REMINDER_MESSAGE,
        ): TemplateSelector(),
        vol.Optional(
            CONF_NOTIFY_DAILY_TIME, description=_suggested(config, CONF_NOTIFY_DAILY_TIME)
        ): TimeSelector(),
        vol.Required(
            CONF_NOTIFY_DAILY_MESSAGE,
            default=config.get(CONF_NOTIFY_DAILY_MESSAGE) or DEFAULT_NOTIFY_DAILY_MESSAGE,
        ): TemplateSelector(),
    }
    return fields


def _adhan_fields(config: dict[str, Any]) -> dict[Any, Any]:
    """Players, media and volume of the adhan (2.7)."""

    def suggested(key: str) -> dict[str, Any] | None:
        value = config.get(key)
        if key in _ADHAN_MEDIA_KEYS:
            value = media_list(value)
        return {"suggested_value": value} if value else None

    fields: dict[Any, Any] = {
        vol.Optional(
            CONF_ADHAN_PLAYERS, description=suggested(CONF_ADHAN_PLAYERS)
        ): EntitySelector(EntitySelectorConfig(domain="media_player", multiple=True)),
    }
    for key in _ADHAN_MEDIA_KEYS:
        fields[vol.Optional(key, description=suggested(key))] = MediaSelector(
            MediaSelectorConfig(accept=["audio/*"], multiple=True)
        )
    fields[
        vol.Required(
            CONF_ADHAN_VOLUME,
            default=int(config.get(CONF_ADHAN_VOLUME, DEFAULT_ADHAN_VOLUME)),
        )
    ] = NumberSelector(
        NumberSelectorConfig(
            min=0, max=100, step=5, mode=NumberSelectorMode.SLIDER, unit_of_measurement="%"
        )
    )
    # Other players paused during the adhan (3.0).
    fields[
        vol.Optional(
            CONF_ADHAN_PAUSE_PLAYERS, description=suggested(CONF_ADHAN_PAUSE_PLAYERS)
        )
    ] = EntitySelector(EntitySelectorConfig(domain="media_player", multiple=True))
    fields[
        vol.Required(
            CONF_ADHAN_RESUME,
            default=bool(config.get(CONF_ADHAN_RESUME, DEFAULT_ADHAN_RESUME)),
        )
    ] = BooleanSelector()
    return fields


def parse_input(
    hass: HomeAssistant, user_input: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, str]]:
    """Flatten the form of a location into the stored keys, or return errors."""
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
    if user_input[CONF_METHOD] == METHOD_CUSTOM:
        data[CONF_FAJR_ANGLE] = float(user_input[CONF_FAJR_ANGLE])
        data[CONF_ISHA_ANGLE] = float(user_input[CONF_ISHA_ANGLE])
    for name in SECTIONS:
        for key, value in user_input.get(name, {}).items():
            if key == CONF_JUMUA_TIME:
                if parse_time(value) is not None:
                    data[key] = parse_time(value).strftime("%H:%M")
            else:
                data[key] = int(value)
    adhan = user_input.get(SECTION_ADHAN, {})
    if players := adhan.get(CONF_ADHAN_PLAYERS):
        data[CONF_ADHAN_PLAYERS] = list(players)
    for key in _ADHAN_MEDIA_KEYS:
        if media := media_list(adhan.get(key)):
            data[key] = media
    data[CONF_ADHAN_VOLUME] = int(adhan.get(CONF_ADHAN_VOLUME, DEFAULT_ADHAN_VOLUME))
    if pause := adhan.get(CONF_ADHAN_PAUSE_PLAYERS):
        data[CONF_ADHAN_PAUSE_PLAYERS] = list(pause)
    data[CONF_ADHAN_RESUME] = bool(adhan.get(CONF_ADHAN_RESUME, DEFAULT_ADHAN_RESUME))
    data.update(_parse_notification(user_input.get(SECTION_NOTIFICATION, {})))
    return data, errors


def _parse_notification(section_input: dict[str, Any]) -> dict[str, Any]:
    """The settings of the notification to store (3.0).

    Messages equal to the default ones are not stored: they follow the
    defaults of later versions.
    """
    data: dict[str, Any] = {}
    if entities := section_input.get(CONF_NOTIFY_ENTITIES):
        data[CONF_NOTIFY_ENTITIES] = list(entities)
    if action := section_input.get(CONF_NOTIFY_ACTION):
        data[CONF_NOTIFY_ACTION] = list(action) if isinstance(action, list) else [action]
    data[CONF_NOTIFY_CALLS] = [
        call
        for call in NOTIFY_CALLS
        if call in section_input.get(CONF_NOTIFY_CALLS, DEFAULT_NOTIFY_CALLS)
    ]
    data[CONF_NOTIFY_ONLY_IF_ENABLED] = bool(
        section_input.get(CONF_NOTIFY_ONLY_IF_ENABLED, DEFAULT_NOTIFY_ONLY_IF_ENABLED)
    )
    data[CONF_NOTIFY_LOCAL_NAMES] = bool(section_input.get(CONF_NOTIFY_LOCAL_NAMES, False))
    data[CONF_NOTIFY_REMINDER] = int(section_input.get(CONF_NOTIFY_REMINDER) or 0)
    if parse_time(section_input.get(CONF_NOTIFY_DAILY_TIME)) is not None:
        data[CONF_NOTIFY_DAILY_TIME] = parse_time(
            section_input[CONF_NOTIFY_DAILY_TIME]
        ).strftime("%H:%M")
    for key, default in _NOTIFY_MESSAGES.items():
        message = (section_input.get(key) or "").strip()
        if message and message != default.strip():
            data[key] = message
    return data


def _default_name(hass: HomeAssistant, location: str) -> str:
    state = hass.states.get(location)
    return state.name if state else DEFAULT_TITLE


class MuslimCalendarConfigFlow(ConfigFlow, domain=DOMAIN):
    """The single entry: shared settings, then the first location."""

    VERSION = 2
    MINOR_VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._shared: dict[str, Any] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Shared settings."""
        if user_input is not None:
            self._shared = parse_shared(user_input)
            return await self.async_step_location()
        return self.async_show_form(
            step_id="user", data_schema=build_shared_schema(self.hass, {})
        )

    async def async_step_location(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The first location."""
        errors: dict[str, str] = {}
        config: dict[str, Any] = {}
        name = _default_name(self.hass, "zone.home")
        if user_input is not None:
            name = user_input.get(CONF_NAME) or name
            data, errors = parse_input(self.hass, user_input)
            if not errors:
                return self.async_create_entry(
                    title=DEFAULT_TITLE,
                    data={},
                    options=self._shared,
                    subentries=[
                        ConfigSubentryData(
                            data=data,
                            subentry_type=SUBENTRY_LOCATION,
                            title=name,
                            unique_id=None,
                        )
                    ],
                )
            config = data
        return self.async_show_form(
            step_id="location",
            data_schema=build_schema(self.hass, config, name),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Options: the shared settings."""
        return MuslimCalendarOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Locations, and actions at a prayer (3.0)."""
        return {
            SUBENTRY_LOCATION: LocationSubentryFlow,
            SUBENTRY_ACTION: PrayerActionSubentryFlow,
        }


class MuslimCalendarOptionsFlow(OptionsFlow):
    """Change the shared settings; the entry reloads to apply them."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The form, filled with the current settings."""
        if user_input is not None:
            return self.async_create_entry(
                data={**self.config_entry.options, **parse_shared(user_input)}
            )
        return self.async_show_form(
            step_id="init",
            data_schema=build_shared_schema(self.hass, entry_config(self.config_entry)),
        )


class LocationSubentryFlow(ConfigSubentryFlow):
    """Add or change a location; the entry reloads to apply it."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """A new location."""
        errors: dict[str, str] = {}
        config: dict[str, Any] = {}
        name = ""
        if user_input is not None:
            data, errors = parse_input(self.hass, user_input)
            name = user_input.get(CONF_NAME) or _default_name(self.hass, data[CONF_LOCATION])
            if not errors:
                return self.async_create_entry(title=name, data=data)
            config = data
        return self.async_show_form(
            step_id="user",
            data_schema=build_schema(self.hass, config, name),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change a location, filled with its settings."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        config = dict(subentry.data)
        name = subentry.title
        if user_input is not None:
            data, errors = parse_input(self.hass, user_input)
            name = user_input.get(CONF_NAME) or name
            if not errors:
                # Keep what the form doesn't show (unique ID prefix, device).
                kept = {
                    key: value
                    for key, value in subentry.data.items()
                    if key not in data and key not in _FORM_KEYS
                }
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=name, data={**kept, **data}
                )
            config = {**config, **data}
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=build_schema(self.hass, config, name),
            errors=errors,
        )


# Keys a form may remove (angles of a method that is no longer custom, Jumu'a).
_FORM_KEYS = (
    CONF_FAJR_ANGLE,
    CONF_ISHA_ANGLE,
    CONF_JUMUA_TIME,
    CONF_ADHAN_PLAYERS,
    *_ADHAN_MEDIA_KEYS,
    CONF_ADHAN_PAUSE_PLAYERS,
    CONF_NOTIFY_ENTITIES,
    CONF_NOTIFY_ACTION,
    CONF_NOTIFY_DAILY_TIME,
    *_NOTIFY_MESSAGES,
)


def _location_choices(entry: ConfigEntry) -> list[SelectOptionDict]:
    return [
        SelectOptionDict(value=subentry.subentry_id, label=subentry.title)
        for subentry in entry.subentries.values()
        if subentry.subentry_type == SUBENTRY_LOCATION
    ]


def build_action_schema(entry: ConfigEntry, config: dict[str, Any]) -> vol.Schema:
    """The form of an action at a prayer (3.0)."""
    locations = _location_choices(entry)
    location = config.get(CONF_RULE_LOCATION)
    if location not in {choice["value"] for choice in locations}:
        location = locations[0]["value"] if locations else vol.UNDEFINED
    return vol.Schema(
        {
            vol.Optional(CONF_NAME, description=_suggested(config, CONF_NAME)): TextSelector(),
            vol.Required(CONF_RULE_LOCATION, default=location): SelectSelector(
                SelectSelectorConfig(options=locations)
            ),
            vol.Required(
                CONF_RULE_PRAYER, default=config.get(CONF_RULE_PRAYER, "maghrib")
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(RULE_PRAYERS), translation_key=CONF_RULE_PRAYER
                )
            ),
            vol.Required(
                CONF_RULE_MOMENT, default=config.get(CONF_RULE_MOMENT, KIND_ADHAN)
            ): SelectSelector(
                SelectSelectorConfig(
                    options=list(RULE_MOMENTS),
                    translation_key=CONF_RULE_MOMENT,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_RULE_OFFSET,
                default=int(config.get(CONF_RULE_OFFSET, DEFAULT_RULE_OFFSET)),
            ): _minutes(RULE_OFFSET_MIN, RULE_OFFSET_MAX),
            vol.Required(
                CONF_RULE_ONLY_IF_ENABLED,
                default=bool(config.get(CONF_RULE_ONLY_IF_ENABLED, True)),
            ): BooleanSelector(),
            vol.Required(
                CONF_RULE_ACTIONS, description=_suggested(config, CONF_RULE_ACTIONS)
            ): ActionSelector(),
        }
    )


def _rule_title(hass: HomeAssistant, entry: ConfigEntry, data: dict[str, Any]) -> str:
    """Default name of a rule: ``Maghrib · adhan``, ``Isha +30 min``."""
    language = entry_config(entry).get(CONF_NAMES_LANGUAGE) or DEFAULT_NAMES_LANGUAGE
    name = prayer_name(data[CONF_RULE_PRAYER], language)
    if data[CONF_RULE_MOMENT] == KIND_OFFSET:
        return f"{name} {data[CONF_RULE_OFFSET]:+d} min"
    return f"{name} · {data[CONF_RULE_MOMENT]}"


async def parse_action_input(
    hass: HomeAssistant, entry: ConfigEntry, user_input: dict[str, Any]
) -> tuple[dict[str, Any], str, dict[str, str]]:
    """Data, title and errors of the form of an action at a prayer."""
    errors: dict[str, str] = {}
    actions = user_input.get(CONF_RULE_ACTIONS) or []
    if isinstance(actions, dict):
        actions = [actions]
    data: dict[str, Any] = {
        CONF_RULE_LOCATION: user_input[CONF_RULE_LOCATION],
        CONF_RULE_PRAYER: user_input[CONF_RULE_PRAYER],
        CONF_RULE_MOMENT: user_input[CONF_RULE_MOMENT],
        CONF_RULE_OFFSET: int(user_input.get(CONF_RULE_OFFSET) or 0),
        CONF_RULE_ONLY_IF_ENABLED: bool(user_input.get(CONF_RULE_ONLY_IF_ENABLED, True)),
        CONF_RULE_ACTIONS: list(actions),
    }
    if data[CONF_RULE_LOCATION] not in {c["value"] for c in _location_choices(entry)}:
        errors[CONF_RULE_LOCATION] = "location_not_available"
    if data[CONF_RULE_MOMENT] == KIND_IQAMAH and data[CONF_RULE_PRAYER] not in FIVE_PRAYERS:
        errors[CONF_RULE_MOMENT] = "no_iqamah"
    if data[CONF_RULE_MOMENT] == KIND_OFFSET and data[CONF_RULE_OFFSET] == 0:
        errors[CONF_RULE_OFFSET] = "offset_zero"
    if not actions:
        errors[CONF_RULE_ACTIONS] = "no_actions"
    else:
        try:
            await async_build_script(hass, data[CONF_RULE_ACTIONS], "check", True)
        except (vol.Invalid, ValueError, HomeAssistantError):
            errors[CONF_RULE_ACTIONS] = "invalid_actions"
    title = (user_input.get(CONF_NAME) or "").strip() or _rule_title(hass, entry, data)
    return data, title, errors


class PrayerActionSubentryFlow(ConfigSubentryFlow):
    """Add or change an action at a prayer (3.0); the entry reloads."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """A new action."""
        entry = self._get_entry()
        errors: dict[str, str] = {}
        config: dict[str, Any] = {}
        if user_input is not None:
            data, title, errors = await parse_action_input(self.hass, entry, user_input)
            if not errors:
                return self.async_create_entry(title=title, data=data)
            config = {**data, CONF_NAME: user_input.get(CONF_NAME)}
        return self.async_show_form(
            step_id="user", data_schema=build_action_schema(entry, config), errors=errors
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change an action, filled with its settings."""
        entry = self._get_entry()
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        config: dict[str, Any] = {**subentry.data, CONF_NAME: subentry.title}
        if user_input is not None:
            data, title, errors = await parse_action_input(self.hass, entry, user_input)
            if not errors:
                return self.async_update_and_abort(entry, subentry, title=title, data=data)
            config = {**data, CONF_NAME: user_input.get(CONF_NAME)}
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=build_action_schema(entry, config),
            errors=errors,
        )
