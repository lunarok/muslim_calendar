"""Fixtures for Muslim Calendar tests."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.muslim_calendar.const import DOMAIN

# Data of an entry created by version 2.0 (Angers, UOIF).
V2_DATA = {
    "location": "custom",
    "lat": 47.47098,
    "lon": -0.636,
    "method": "france",
    "adjust_fajr": 0,
    "adjust_dhuhr": 0,
    "adjust_asr": 0,
    "adjust_maghrib": 0,
    "adjust_isha": 0,
    "iqamah_fajr": 10,
    "iqamah_dhuhr": 10,
    "iqamah_asr": 10,
    "iqamah_maghrib": 5,
    "iqamah_isha": 5,
    "tulu_offset": 20,
    "istiwa_offset": 10,
    "ghurub_offset": 15,
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations in all tests."""
    return


@pytest.fixture
async def time_zone(hass: HomeAssistant) -> None:
    """Home Assistant in Paris."""
    await hass.config.async_set_time_zone("Europe/Paris")


@pytest.fixture
def v2_entry(hass: HomeAssistant) -> MockConfigEntry:
    """An entry as created by version 2.0, with options that were never applied."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Muslim Calendar (Custom)",
        data=V2_DATA,
        options={**V2_DATA, "method": "makkah"},
        version=1,
        minor_version=1,
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture(autouse=True)
def config_dir(request: pytest.FixtureRequest, tmp_path):
    """Home Assistant writes its files (Assist sentences) in a temporary folder,
    not in the testing configuration of the plugin."""
    if "hass" in request.fixturenames:
        hass = request.getfixturevalue("hass")
        hass.config.config_dir = str(tmp_path)
        (tmp_path / "configuration.yaml").write_text("", encoding="utf-8")
    return tmp_path
