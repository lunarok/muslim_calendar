"""Actions of Muslim Calendar.

``set_month_start``: the calculated calendar (Umm al-Qura) can differ by a
day from the start of a month announced after the crescent was sighted,
and the difference changes from one month and one country to another.
This action sets the first day of one Hijri month (Ramadan, Shawwal, Dhu
al-Hijjah...), or clears it to go back to the calculation. Other months
keep the calculation and the global offset. Since 2.5 the corrections are
shared by every location.

``get_times`` (2.5): times of a day or of several days, for one location or
all of them, as a response (print a timetable, answer with Assist...).

``get_hijri`` (2.5): the Hijri date of a Gregorian day, its events and
whether fasting is recommended.

``play_adhan`` (2.7): plays the adhan of a prayer (2.7.1: or its call at the
iqamah) at once on the players of a location, whatever its switch, to test
the settings.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from . import calculations as calc
from . import names
from .const import (
    ADHAN_PRAYERS,
    CONF_EXTRA_EVENTS,
    CONF_HIJRI_OFFSET,
    CONF_MAKRUH_FASTS,
    CONF_MONTH_STARTS,
    CONF_NAMES_LANGUAGE,
    DEFAULT_EXTRA_EVENTS,
    DEFAULT_MAKRUH_FASTS,
    DOMAIN,
    KIND_ADHAN,
    KIND_IQAMAH,
)
from .coordinator import (
    MuslimCalendarConfigEntry,
    MuslimCalendarCoordinator,
    entry_config,
)
from .names import DEFAULT_NAMES_LANGUAGE

SERVICE_SET_MONTH_START = "set_month_start"
SERVICE_GET_TIMES = "get_times"
SERVICE_GET_HIJRI = "get_hijri"
SERVICE_PLAY_ADHAN = "play_adhan"
ATTR_PRAYER = "prayer"
ATTR_KIND = "kind"
ATTR_DEVICE_ID = "device_id"
ATTR_DAYS = "days"
MAX_DAYS = 366
ATTR_CONFIG_ENTRY_ID = "config_entry_id"
ATTR_YEAR = "hijri_year"
ATTR_MONTH = "hijri_month"
ATTR_DATE = "date"

# A sighting is never more than a couple of days away from the calculation:
# a larger gap is a typing error (wrong year or month).
MAX_GAP_DAYS = 3

SET_MONTH_START_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_YEAR): vol.All(vol.Coerce(int), vol.Range(min=1343, max=1500)),
        vol.Required(ATTR_MONTH): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Optional(ATTR_DATE): cv.date,
    }
)


GET_TIMES_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_DEVICE_ID): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional(ATTR_DATE): cv.date,
        vol.Optional(ATTR_DAYS, default=1): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=MAX_DAYS)
        ),
    }
)

GET_HIJRI_SCHEMA = vol.Schema({vol.Optional(ATTR_DATE): cv.date})

PLAY_ADHAN_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_DEVICE_ID): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional(ATTR_PRAYER, default="dhuhr"): vol.In(ADHAN_PRAYERS),
        vol.Optional(ATTR_KIND, default=KIND_ADHAN): vol.In((KIND_ADHAN, KIND_IQAMAH)),
    }
)


def _entries(hass: HomeAssistant, entry_id: str | None) -> list[MuslimCalendarConfigEntry]:
    entries = [
        entry
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
        and (entry_id is None or entry.entry_id == entry_id)
    ]
    if not entries:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="entry_not_found"
        )
    return entries


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""

    async def set_month_start(call: ServiceCall) -> None:
        year, month = call.data[ATTR_YEAR], call.data[ATTR_MONTH]
        first: date | None = call.data.get(ATTR_DATE)
        key = calc.month_start_key(year, month)
        for entry in _entries(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)):
            starts = dict(entry.data.get(CONF_MONTH_STARTS, {}))
            if first is None:
                if starts.pop(key, None) is None:
                    continue
            else:
                offset = int(entry_config(entry).get(CONF_HIJRI_OFFSET, 0))
                computed = await hass.async_add_executor_job(
                    calc.computed_month_start, year, month, offset
                )
                if abs((first - computed).days) > MAX_GAP_DAYS:
                    raise ServiceValidationError(
                        translation_domain=DOMAIN,
                        translation_key="month_start_too_far",
                        translation_placeholders={
                            "date": first.isoformat(),
                            "computed": computed.isoformat(),
                            "days": str(MAX_GAP_DAYS),
                        },
                    )
                starts[key] = first.isoformat()
            # The entry reloads and recomputes its calendar.
            hass.config_entries.async_update_entry(
                entry, data={**entry.data, CONF_MONTH_STARTS: starts}
            )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_MONTH_START,
        set_month_start,
        schema=SET_MONTH_START_SCHEMA,
    )

    async def get_times(call: ServiceCall) -> ServiceResponse:
        coordinators = _coordinators(hass, call.data.get(ATTR_DEVICE_ID))
        days: int = call.data[ATTR_DAYS]
        locations = []
        for coordinator in coordinators:
            settings = coordinator.settings
            if settings is None:
                continue
            tz = coordinator.time_zone()
            # Today of the location, in its time zone (2.7.2).
            first: date = call.data.get(ATTR_DATE) or dt_util.now(tz).date()
            table = await hass.async_add_executor_job(_table, settings, first, days, tz)
            locations.append(
                {
                    "name": coordinator.subentry.title,
                    "device_id": coordinator.device_id,
                    "method": settings.method,
                    "time_zone": str(tz),
                    "days": table,
                }
            )
        return {"locations": locations}

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_TIMES,
        get_times,
        schema=GET_TIMES_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )

    async def get_hijri(call: ServiceCall) -> ServiceResponse:
        entry = _entries(hass, None)[0]
        config = entry_config(entry)
        day: date = call.data.get(ATTR_DATE) or dt_util.now().date()
        return await hass.async_add_executor_job(_hijri_response, config, day)

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_HIJRI,
        get_hijri,
        schema=GET_HIJRI_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )


    async def play_adhan(call: ServiceCall) -> None:
        prayer, kind = call.data[ATTR_PRAYER], call.data[ATTR_KIND]
        coordinators = [
            c
            for c in _coordinators(hass, call.data.get(ATTR_DEVICE_ID))
            if c.adhan.players and c.adhan.choices(prayer, kind)
        ]
        if not coordinators:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="adhan_not_configured"
            )
        for coordinator in coordinators:
            # The volume is set back at the end of the adhan: don't wait.
            hass.async_create_background_task(
                coordinator.adhan.async_play(prayer, kind=kind),
                f"{DOMAIN} adhan test {coordinator.subentry.title}",
            )

    hass.services.async_register(
        DOMAIN, SERVICE_PLAY_ADHAN, play_adhan, schema=PLAY_ADHAN_SCHEMA
    )


def _coordinators(
    hass: HomeAssistant, device_ids: list[str] | None
) -> list[MuslimCalendarCoordinator]:
    """Coordinators of the devices asked for, or of every location."""
    coordinators = [
        coordinator
        for entry in _entries(hass, None)
        for coordinator in entry.runtime_data.values()
    ]
    if device_ids:
        coordinators = [c for c in coordinators if c.device_id in device_ids]
    if not coordinators:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="location_not_found"
        )
    return coordinators


def _table(
    settings: calc.Settings, first: date, days: int, tz
) -> list[dict[str, Any]]:
    return [calc.day_table(settings, first + timedelta(days=i), tz) for i in range(days)]


def _hijri_response(config: dict[str, Any], day: date) -> dict[str, Any]:
    offset = int(config.get(CONF_HIJRI_OFFSET, 0))
    month_starts = calc.parse_month_starts(config.get(CONF_MONTH_STARTS))
    lang = config.get(CONF_NAMES_LANGUAGE, DEFAULT_NAMES_LANGUAGE)
    try:
        info = calc.hijri_info(day, offset, month_starts)
    except (OverflowError, ValueError) as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="date_out_of_range",
            translation_placeholders={"date": day.isoformat()},
        ) from err
    events = calc.find_events(
        day,
        days=1,
        offset=offset,
        month_starts=month_starts,
        extra=config.get(CONF_EXTRA_EVENTS, DEFAULT_EXTRA_EVENTS),
    )
    fast = calc.fasting(
        day, offset, month_starts, bool(config.get(CONF_MAKRUH_FASTS, DEFAULT_MAKRUH_FASTS))
    )
    return {
        "date": day.isoformat(),
        "hijri": f"{info['day']:02d}-{info['month']:02d}-{info['year']}",
        "day": info["day"],
        "month": info["month"],
        "month_key": info["month_key"],
        "month_name": info["month_name"],
        "year": info["year"],
        "date_full": info["date_full"],
        "date_local": names.hijri_date(info["day"], info["month"], info["year"], lang),
        "date_arabic": names.hijri_date(info["day"], info["month"], info["year"], "ar"),
        "events": [
            {
                "name": ev["name"],
                "name_local": names.event_name(ev["name"], lang),
                "night": ev["night"],
            }
            for ev in events
        ],
        "fasting_recommended": fast["recommended"],
        "fasting_reasons": fast["reasons"],
        "fasting_forbidden": fast["forbidden"],
        "fasting_disliked": fast["disliked"],
        "fasting_disliked_reason": fast["disliked_reason"],
        "ramadan": fast["ramadan"],
    }

