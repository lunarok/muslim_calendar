"""Config and options flows."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.muslim_calendar.const import DOMAIN

FORM = {
    "name": "Home",
    "location": "custom",
    "coordinates": {"latitude": 47.47098, "longitude": -0.636},
    "method": "custom",
    "asr_madhab": "hanafi",
    "fajr_angle": 12.0,
    "isha_angle": 12.0,
    "adjustments": {
        "adjust_fajr": 2,
        "adjust_dhuhr": 0,
        "adjust_asr": 0,
        "adjust_maghrib": 0,
        "adjust_isha": 0,
        "imsak_offset": 10,
    },
    "iqamah": {
        "iqamah_fajr": 15,
        "iqamah_dhuhr": 10,
        "iqamah_asr": 10,
        "iqamah_maghrib": 5,
        "iqamah_isha": 5,
        "jumua_time": "13:30:00",
    },
    "makruh": {"tulu_offset": 20, "istiwa_offset": 10, "ghurub_offset": 15},
    "adhan": {"adhan_volume": 0},
    "notification": {},
}
SHARED = {
    "names_language": "ar",
    "hijri_day_start": "maghrib",
    "hijri_offset": -1,
    "extra_events": ["white_days", "tasua"],
    "makruh_fasts": True,
    "assist_sentences": True,
}


async def _create(hass: HomeAssistant, form: dict) -> dict:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], SHARED)
    assert result["step_id"] == "location"
    return await hass.config_entries.flow.async_configure(result["flow_id"], form)


async def test_create_custom_location(hass: HomeAssistant) -> None:
    """Shared settings, then the first location, flattened into the keys of 2.0."""
    result = await _create(hass, FORM)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Muslim Calendar"
    entry = result["result"]
    assert (entry.version, entry.minor_version) == (2, 1)
    # Extra events are stored in the order of the integration.
    assert entry.options == {**SHARED, "extra_events": ["tasua", "white_days"]}
    (location,) = entry.subentries.values()
    assert location.title == "Home"
    data = location.data
    assert data["lat"] == 47.47098
    assert data["adjust_fajr"] == 2
    assert data["iqamah_fajr"] == 15
    assert data["jumua_time"] == "13:30"
    assert data["fajr_angle"] == 12.0
    assert data["asr_madhab"] == "hanafi"
    assert "adjustments" not in data
    assert "names_language" not in data


async def test_single_entry(hass: HomeAssistant) -> None:
    """A second location is a subentry, not a second entry."""
    await _create(hass, FORM)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_zone_home(hass: HomeAssistant) -> None:
    """zone.home is offered and its coordinates are stored."""
    hass.states.async_set("zone.home", "0", {"latitude": 48.85, "longitude": 2.35})
    result = await _create(hass, {**FORM, "location": "zone.home", "method": "france"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    (location,) = result["result"].subentries.values()
    assert (location.data["lat"], location.data["lon"]) == (48.85, 2.35)
    assert "fajr_angle" not in location.data


async def test_options_are_shared(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN, version=2, minor_version=1, options={"hijri_day_start": "midnight"}
    )
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(result["flow_id"], SHARED)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["hijri_offset"] == -1
    assert entry.options["names_language"] == "ar"


async def test_add_and_change_a_location(hass: HomeAssistant) -> None:
    """Add a person who travels, then change it: hidden keys are kept."""
    hass.states.async_set(
        "person.me", "home", {"latitude": 47.47, "longitude": -0.55, "friendly_name": "Me"}
    )
    entry = MockConfigEntry(domain=DOMAIN, version=2, minor_version=1, options=SHARED)
    entry.add_to_hass(hass)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "location"), context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {**FORM, "name": "", "location": "person.me", "method": "mwl"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    (location,) = entry.subentries.values()
    assert location.title == "Me"
    assert location.data["location"] == "person.me"

    hass.config_entries.async_update_subentry(
        entry, location, data={**location.data, "unique_id_prefix": "abc"}
    )
    result = await entry.start_subentry_reconfigure_flow(hass, location.subentry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {**FORM, "name": "Travel", "location": "person.me", "method": "kuwait",
         # A cleared time is left out by the frontend.
         "iqamah": {k: v for k, v in FORM["iqamah"].items() if k != "jumua_time"}},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    location = entry.subentries[location.subentry_id]
    assert location.title == "Travel"
    assert location.data["method"] == "kuwait"
    assert location.data["unique_id_prefix"] == "abc"
    assert "jumua_time" not in location.data


async def test_names_language_defaults(hass: HomeAssistant) -> None:
    """A new entry follows the language of Home Assistant; a migrated one stays."""
    hass.config.language = "fr"
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "names_language").default() == "fr"

    entry = MockConfigEntry(
        domain=DOMAIN, version=2, minor_version=1, options={"hijri_day_start": "midnight"}
    )
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "names_language").default() == "en"


async def test_adhan_section(hass: HomeAssistant) -> None:
    """2.7: players, media and volume of the adhan; cleared fields are removed."""
    entry = MockConfigEntry(domain=DOMAIN, version=2, minor_version=1, options=SHARED)
    entry.add_to_hass(hass)
    media = {
        "media_content_id": "media-source://media_source/local/adhan.mp3",
        "media_content_type": "audio/mpeg",
        "metadata": {"title": "adhan.mp3"},
    }
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "location"), context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            **FORM,
            "adhan": {
                "adhan_players": ["media_player.living_room"],
                "adhan_media": [media, {**media, "media_content_id": "media-source://media_source/local/adhan2.mp3"}],
                "adhan_media_fajr": media,
                "iqamah_media": [media],
                "adhan_volume": 40,
            },
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    (location,) = entry.subentries.values()
    assert location.data["adhan_players"] == ["media_player.living_room"]
    stored = {"media_content_id": media["media_content_id"], "media_content_type": "audio/mpeg"}
    assert location.data["adhan_media"] == [
        stored,
        {**stored, "media_content_id": "media-source://media_source/local/adhan2.mp3"},
    ]
    # A single media (2.7.0 frontend) is stored as a list too.
    assert location.data["adhan_media_fajr"] == [stored]
    assert location.data["iqamah_media"] == [stored]
    assert "adhan_media_dhuhr" not in location.data
    assert location.data["adhan_volume"] == 40
    assert "adhan" not in location.data

    result = await entry.start_subentry_reconfigure_flow(hass, location.subentry_id)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {**FORM, "adhan": {"adhan_volume": 0}}
    )
    assert result["reason"] == "reconfigure_successful"
    data = entry.subentries[location.subentry_id].data
    assert "adhan_players" not in data
    assert "adhan_media" not in data
    assert "iqamah_media" not in data
    assert data["adhan_volume"] == 0
