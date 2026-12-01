"""Config and options flows."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.muslim_calendar.const import DOMAIN

from .conftest import V2_DATA

FORM = {
    "location": "custom",
    "coordinates": {"latitude": 47.47098, "longitude": -0.636},
    "method": "custom",
    "asr_madhab": "hanafi",
    "names_language": "ar",
    "fajr_angle": 12.0,
    "isha_angle": 12.0,
    "adjustments": {
        "adjust_fajr": 2,
        "adjust_dhuhr": 0,
        "adjust_asr": 0,
        "adjust_maghrib": 0,
        "adjust_isha": 0,
        "hijri_offset": -1,
    },
    "iqamah": {
        "iqamah_fajr": 15,
        "iqamah_dhuhr": 10,
        "iqamah_asr": 10,
        "iqamah_maghrib": 5,
        "iqamah_isha": 5,
    },
    "makruh": {"tulu_offset": 20, "istiwa_offset": 10, "ghurub_offset": 15},
}


async def test_create_custom_location(hass: HomeAssistant) -> None:
    """The sections are flattened into the keys of version 2.0."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], FORM)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    data = result["data"]
    assert data["lat"] == 47.47098
    assert data["adjust_fajr"] == 2
    assert data["iqamah_fajr"] == 15
    assert data["hijri_offset"] == -1
    assert data["fajr_angle"] == 12.0
    assert data["asr_madhab"] == "hanafi"
    assert data["names_language"] == "ar"
    assert "adjustments" not in data


async def test_zone_home(hass: HomeAssistant) -> None:
    """zone.home is offered and its coordinates are stored."""
    hass.states.async_set("zone.home", "0", {"latitude": 48.85, "longitude": 2.35})
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**FORM, "location": "zone.home", "method": "france"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (result["data"]["lat"], result["data"]["lon"]) == (48.85, 2.35)
    assert "fajr_angle" not in result["data"]


async def test_options(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**FORM, "method": "mwl"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["method"] == "mwl"
    assert entry.options["iqamah_fajr"] == 15


async def test_names_language_defaults(hass: HomeAssistant) -> None:
    """A new entry follows the language of Home Assistant; an old one stays English."""
    hass.config.language = "fr"
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "names_language").default() == "fr"

    entry = MockConfigEntry(domain=DOMAIN, data=V2_DATA, minor_version=2)
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "names_language").default() == "en"
