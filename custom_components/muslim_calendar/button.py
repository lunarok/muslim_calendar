"""Announcement buttons of Muslim Calendar (2.7.1).

Google Home (and Alexa) only get the entities exposed by Home Assistant,
not the questions of Assist. A button is a scene there: "Hey Google,
activate Next prayer" presses it, and the answer is spoken on the players
of the location (section "Adhan"), with the text-to-speech engine chosen
there or the first one of Home Assistant. Same answers as Assist, in the
language of Home Assistant.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import assist
from .const import CONF_ANNOUNCE_TTS, DOMAIN
from .coordinator import MuslimCalendarConfigEntry, MuslimCalendarCoordinator
from .entity import MuslimCalendarEntity


@dataclass(frozen=True, kw_only=True)
class AnnounceDescription(ButtonEntityDescription):
    """What a button says."""

    text: Callable[[assist.Location, str], str]


BUTTONS = (
    AnnounceDescription(
        key="announce_next_prayer",
        icon="mdi:account-voice",
        text=lambda location, lang: assist.next_prayer_answer(
            [location], dt_util.now(), lang
        ),
    ),
    AnnounceDescription(
        key="announce_day_times",
        icon="mdi:clock-outline",
        text=assist.day_times_answer,
    ),
    AnnounceDescription(
        key="announce_hijri_date",
        icon="mdi:calendar-star",
        text=assist.hijri_date_answer,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MuslimCalendarConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the buttons of each location."""
    for subentry_id, coordinator in entry.runtime_data.items():
        async_add_entities(
            [AnnounceButton(coordinator, description) for description in BUTTONS],
            config_subentry_id=subentry_id,
        )


class AnnounceButton(MuslimCalendarEntity, ButtonEntity):
    """Speaks an answer on the players of the location."""

    entity_description: AnnounceDescription

    def __init__(
        self, coordinator: MuslimCalendarCoordinator, description: AnnounceDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key, description.key)
        self.entity_description = description

    def message(self) -> str:
        """The text, in the language of Home Assistant."""
        lang = assist.answer_language(self.hass.config.language)
        location = assist.Location(self.coordinator.subentry.title, self.coordinator.data)
        return self.entity_description.text(location, lang)

    async def async_press(self) -> None:
        """Speak the answer."""
        players = self.coordinator.adhan.players
        engine = self.coordinator.config.get(CONF_ANNOUNCE_TTS) or next(
            iter(self.hass.states.async_entity_ids("tts")), None
        )
        if not players or engine is None:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="announce_not_configured"
            )
        await self.hass.services.async_call(
            "tts",
            "speak",
            {
                "entity_id": engine,
                "media_player_entity_id": players,
                "message": self.message(),
            },
            blocking=True,
        )
