"""Actions of Muslim Calendar.

``set_month_start``: the calculated calendar (Umm al-Qura) can differ by a
day from the start of a month announced after the crescent was sighted,
and the difference changes from one month and one country to another.
This action sets the first day of one Hijri month (Ramadan, Shawwal, Dhu
al-Hijjah...), or clears it to go back to the calculation. Other months
keep the calculation and the global offset.
"""

from __future__ import annotations

from datetime import date

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv

from . import calculations as calc
from .const import CONF_HIJRI_OFFSET, CONF_MONTH_STARTS, DOMAIN
from .coordinator import MuslimCalendarConfigEntry, entry_config

SERVICE_SET_MONTH_START = "set_month_start"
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

