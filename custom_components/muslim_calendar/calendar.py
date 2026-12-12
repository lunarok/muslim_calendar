"""Calendar of Muslim Calendar: Islamic events and the start of each Hijri month.

Days are all-day events. When the Hijri day starts at Maghrib, the nights
(Laylat al-Qadr, the last ten nights...) run from Maghrib of the evening
before to Fajr. Any range can be shown: it is computed when asked for.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import calculations as calc
from . import names
from .coordinator import MuslimCalendarConfigEntry
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [MuslimCalendarCalendar(coordinator, "islamic_events", "calendar")],
            config_subentry_id=subentry_id,
        )


def _event(ev: dict[str, Any], lang: str) -> CalendarEvent:
    summary = names.event_name(ev["name"], lang)
    description = "" if lang == "ar" else ev["arabic"]
    uid = f"event_{ev['hijri']}_{ev['name']}"
    if ev["all_day"]:
        return _all_day(date.fromisoformat(ev["gregorian"]), summary, description, uid)
    return CalendarEvent(
        start=ev["start"], end=ev["end"], summary=summary, description=description, uid=uid
    )


def _month(ms: dict[str, Any], lang: str) -> CalendarEvent:
    return _all_day(
        date.fromisoformat(ms["gregorian"]),
        names.month_start(ms["month"], lang),
        "",
        f"month_{ms['hijri']}",
    )


def _all_day(day: date, summary: str, description: str, uid: str) -> CalendarEvent:
    # The end of an all-day event is exclusive: the next day.
    return CalendarEvent(
        start=day,
        end=day + timedelta(days=1),
        summary=summary,
        description=description,
        uid=uid,
    )


def _sort_key(ev: CalendarEvent) -> datetime:
    return ev.start_datetime_local


class MuslimCalendarCalendar(MuslimCalendarEntity, CalendarEntity):
    """Islamic events and Hijri month starts."""

    _attr_icon = "mdi:calendar-star"

    @property
    def event(self) -> CalendarEvent | None:
        """The current or next event."""
        data: dict[str, Any] = self.coordinator.data
        lang = data["names_language"]
        now = dt_util.now()
        events = [_event(ev, lang) for ev in data["upcoming_events"]]
        events.extend(_month(ms, lang) for ms in data["month_starts"])
        upcoming = [ev for ev in events if ev.end_datetime_local > now]
        return min(upcoming, key=_sort_key, default=None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events between two dates, computed for that range."""
        settings = self.coordinator.settings
        if settings is None:
            return []
        tz = self.coordinator.time_zone()
        start = dt_util.as_local(start_date)
        end = dt_util.as_local(end_date)
        events, months = await hass.async_add_executor_job(
            calc.calendar_items, settings, start.date(), end.date(), tz
        )
        lang = self.coordinator.data["names_language"]
        result = [_event(ev, lang) for ev in events]
        result.extend(_month(ms, lang) for ms in months)
        return sorted(
            (
                ev
                for ev in result
                if ev.start_datetime_local < end and ev.end_datetime_local > start
            ),
            key=_sort_key,
        )
