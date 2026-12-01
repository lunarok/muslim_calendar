"""Calendar of Muslim Calendar: Islamic events and the start of each Hijri month."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import names
from .coordinator import MuslimCalendarConfigEntry
from .entity import MuslimCalendarEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar."""
    async_add_entities([MuslimCalendarCalendar(entry.runtime_data, "islamic_events", "calendar")])


def _all_day(day: date, summary: str, description: str, uid: str) -> CalendarEvent:
    # The end of an all-day event is exclusive: the next day.
    return CalendarEvent(
        start=day,
        end=day + timedelta(days=1),
        summary=summary,
        description=description,
        uid=uid,
    )


class MuslimCalendarCalendar(MuslimCalendarEntity, CalendarEntity):
    """Islamic events and Hijri month starts, as all-day events."""

    _attr_icon = "mdi:calendar-star"

    def _events(self) -> list[CalendarEvent]:
        data: dict[str, Any] = self.coordinator.data
        lang = data["names_language"]
        events = [
            _all_day(
                date.fromisoformat(ev["gregorian"]),
                names.event_name(ev["name"], lang),
                "" if lang == "ar" else ev["arabic"],
                f"event_{ev['hijri']}_{ev['name']}",
            )
            for ev in data["all_events"]
        ]
        events.extend(
            _all_day(
                date.fromisoformat(ms["gregorian"]),
                names.month_start(ms["month"], lang),
                "",
                f"month_{ms['hijri']}",
            )
            for ms in data["month_starts"]
        )
        return sorted(events, key=lambda ev: ev.start)

    @property
    def event(self) -> CalendarEvent | None:
        """The current or next event."""
        today = self.coordinator.data["today"]
        return next((ev for ev in self._events() if ev.end > today), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events between two dates."""
        start, end = start_date.date(), end_date.date()
        return [ev for ev in self._events() if ev.start <= end and ev.end > start]
