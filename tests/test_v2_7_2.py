"""Version 2.7.2: a location in another time zone (a phone that travels)."""

from __future__ import annotations

from datetime import datetime, timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.muslim_calendar import assist
from custom_components.muslim_calendar import calculations as calc
from custom_components.muslim_calendar.const import DOMAIN

from .test_v2_5 import LOCATION, _entry, _setup, _state, _sub

JAKARTA = {"latitude": -6.2, "longitude": 106.8}


def test_time_zone_at() -> None:
    assert calc.time_zone_at(-6.2, 106.8) == "Asia/Jakarta"
    assert calc.time_zone_at(21.42, 39.83) == "Asia/Riyadh"
    assert calc.time_zone_at(47.47, -0.55) == "Europe/Paris"
    assert calc.time_zone_at(40.0, -30.0) == "Etc/GMT+2"  # Atlantic


async def test_phone_in_jakarta(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    """Home Assistant in Paris, the phone in Jakarta (UTC+7) on 1 December 2026
    at 20:00 in Paris: it is already 2 December there. Its times are those of
    2 December, in the time zone of Jakarta; home keeps Paris."""
    paris = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 1, 20, 0, tzinfo=paris))
    hass.states.async_set("person.me", "away", JAKARTA)
    entry = _entry(
        hass,
        ("Home", {**LOCATION, "location": "zone.home"}),
        ("Me", {**LOCATION, "location": "person.me"}),
    )
    hass.states.async_set("zone.home", "0", {"latitude": 47.47, "longitude": -0.55})
    await _setup(hass, entry)
    home = entry.runtime_data[_sub(entry, "Home")]
    me = entry.runtime_data[_sub(entry, "Me")]
    assert str(home.time_zone()) == "Europe/Paris"
    assert str(me.time_zone()) == "Asia/Jakarta"
    assert me.data["today"].isoformat() == "2026-12-02"
    assert home.data["today"].isoformat() == "2026-12-01"

    fajr = _state(hass, "sensor", f"{_sub(entry, 'Me')}_prayer_0_prayer_times_fajr")
    local = me.data["prayer_times"]["fajr"]
    assert local.tzinfo is not None and str(local.tzinfo) == "Asia/Jakarta"
    # Fajr in Jakarta is around 04:00 local time.
    assert 3 <= local.hour <= 5
    assert fajr.attributes["local_time"] == local.strftime("%H:%M")
    assert fajr.attributes["time_zone"] == "Asia/Jakarta"
    nxt = _state(hass, "sensor", f"{_sub(entry, 'Me')}_next_prayer")
    assert nxt.attributes["time_zone"] == "Asia/Jakarta"

    # Assist answers in the local time of each location.
    answer = assist.prayer_time_answer(
        [assist.Location("Me", me.data)], "fajr", dt_util.now(), "en"
    )
    assert answer == f"Fajr is at {local.strftime('%H:%M')}."

    # get_times: today of the location, in its time zone.
    response = await hass.services.async_call(
        DOMAIN, "get_times", {"device_id": me.device_id}, blocking=True, return_response=True
    )
    (location,) = response["locations"]
    assert location["time_zone"] == "Asia/Jakarta"
    assert location["days"][0]["date"] == "2026-12-02"
    assert location["days"][0]["fajr"] == local.strftime("%H:%M")


async def test_time_zone_follows_the_phone(
    hass: HomeAssistant, time_zone, freezer: FrozenDateTimeFactory
) -> None:
    hass.states.async_set("person.me", "home", {"latitude": 47.47, "longitude": -0.55})
    entry = _entry(hass, ("Me", {**LOCATION, "location": "person.me"}))
    await _setup(hass, entry)
    me = entry.runtime_data[_sub(entry, "Me")]
    assert str(me.time_zone()) == "Europe/Paris"
    hass.states.async_set("person.me", "away", JAKARTA)
    await hass.async_block_till_done()
    freezer.tick(timedelta(seconds=15))  # debouncer of the coordinator
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert str(me.time_zone()) == "Asia/Jakarta"
    assert str(me.data["prayer_times"]["fajr"].tzinfo) == "Asia/Jakarta"
