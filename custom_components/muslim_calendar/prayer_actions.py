"""Actions and text notification at a prayer (3.0).

So that nothing else is needed around the adhan, each location may have:

- **actions at a prayer**: rules added with "Add prayer action" (subentries
  of the type ``prayer_action``). A rule follows a prayer of a location
  (Fajr… Isha, Shuruq, Jumu'a) at its adhan, its iqamah, or some minutes
  before or after it, and runs actions (the editor of the actions of
  scripts: shutters, scenes, lights, scripts...);
- **a text notification** (section "Notification" of the location): to
  ``notify`` entities (``notify.send_message``) or to an action of the
  user, at the adhans and iqamahs chosen, with a reminder before the prayer
  and the times of the day at a set time.

Everything runs in the background, at the minute of the prayer: an action
never delays the adhan, and an error is logged without stopping the adhan,
the other actions or the notification. Like the prayer events, nothing
runs for a prayer that passed while Home Assistant was stopped.

Variables of the templates: ``prayer`` (``fajr``… ``isha``, ``shuruq``,
``jumua``), ``prayer_name``, ``prayer_label`` (icon and name), ``kind``
(``adhan``, ``iqamah``, ``offset``), ``offset`` (minutes), ``time`` (time of
the prayer, a datetime in the time zone of the location), ``at`` (time of
the moment: the iqamah, or the prayer moved by the offset), ``location``,
``adhan_enabled``, ``hijri_date`` and ``next_prayer`` (``prayer``, ``name``,
``time``).
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, TemplateError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.script import (
    SCRIPT_MODE_PARALLEL,
    Script,
    async_validate_actions_config,
)
from homeassistant.helpers.template import Template
from homeassistant.util import dt as dt_util

from . import calculations as calc
from . import names
from .const import (
    ADHAN_PRAYERS,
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
    CONF_RULE_MOMENT,
    CONF_RULE_OFFSET,
    CONF_RULE_ONLY_IF_ENABLED,
    CONF_RULE_PRAYER,
    DAY_TIMES,
    DEFAULT_NOTIFY_CALLS,
    DEFAULT_NOTIFY_DAILY_MESSAGE,
    DEFAULT_NOTIFY_IQAMAH_MESSAGE,
    DEFAULT_NOTIFY_MESSAGE,
    DEFAULT_NOTIFY_ONLY_IF_ENABLED,
    DEFAULT_NOTIFY_REMINDER_MESSAGE,
    DOMAIN,
    JUMUA,
    KIND_ADHAN,
    KIND_IQAMAH,
    KIND_OFFSET,
    NOTIFY_ATTEMPTS,
    NOTIFY_RETRY_SECONDS,
    PRAYERS,
)

if TYPE_CHECKING:
    from .coordinator import MuslimCalendarCoordinator

_LOGGER = logging.getLogger(__name__)

# Kind of the reminder and of the daily times, in the variables.
KIND_REMINDER = "reminder"
KIND_DAILY = "daily"


@dataclass
class RunStats:
    """Diagnostics of a rule or of the notification."""

    runs: int = 0
    last_run: datetime | None = None
    last_error: str | None = None
    errors: int = 0

    def as_dict(self) -> dict[str, Any]:
        """For the diagnostics."""
        return {
            "runs": self.runs,
            "errors": self.errors,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "last_error": self.last_error,
        }


@dataclass
class PrayerRule:
    """A rule: actions at a moment of a prayer."""

    subentry_id: str
    name: str
    prayer: str
    moment: str
    offset: int
    only_if_enabled: bool
    actions: list[dict[str, Any]]
    script: Script | None = None
    stats: RunStats = field(default_factory=RunStats)

    @classmethod
    def from_subentry(cls, subentry: ConfigSubentry) -> PrayerRule:
        """A rule from its subentry."""
        data = subentry.data
        return cls(
            subentry_id=subentry.subentry_id,
            name=subentry.title,
            prayer=data[CONF_RULE_PRAYER],
            moment=data.get(CONF_RULE_MOMENT, KIND_ADHAN),
            offset=int(data.get(CONF_RULE_OFFSET) or 0),
            only_if_enabled=bool(data.get(CONF_RULE_ONLY_IF_ENABLED, True)),
            actions=list(data.get(CONF_RULE_ACTIONS) or []),
        )


def _continue_on_error(actions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """An error in one action doesn't stop the next ones, unless the action
    says otherwise."""
    return [
        {"continue_on_error": True, **action} if isinstance(action, dict) else action
        for action in actions
    ]


async def async_build_script(
    hass: HomeAssistant, actions: list[dict[str, Any]], name: str, continue_on_error: bool
) -> Script:
    """Validate actions and make a script of them (raises vol.Invalid or
    HomeAssistantError when they are not valid)."""
    if continue_on_error:
        actions = _continue_on_error(actions)
    sequence = await async_validate_actions_config(hass, cv.SCRIPT_SCHEMA(actions))
    return Script(
        hass,
        sequence,
        name,
        DOMAIN,
        script_mode=SCRIPT_MODE_PARALLEL,
        max_runs=10,
        logger=_LOGGER,
    )


class PrayerAutomations:
    """Rules and notification of one location."""

    def __init__(self, hass: HomeAssistant, coordinator: MuslimCalendarCoordinator) -> None:
        """Initialize from the settings of the location."""
        self.hass = hass
        self.coordinator = coordinator
        self.rules: list[PrayerRule] = []
        config = coordinator.config
        self.location = coordinator.subentry.title
        self.language: str = config.get(CONF_NAMES_LANGUAGE) or names.DEFAULT_NAMES_LANGUAGE
        # Notification.
        self.notify_entities: list[str] = list(config.get(CONF_NOTIFY_ENTITIES) or [])
        self.notify_actions: list[dict[str, Any]] = list(config.get(CONF_NOTIFY_ACTION) or [])
        self.notify_script: Script | None = None
        self.notify_calls: set[str] = set(config.get(CONF_NOTIFY_CALLS, DEFAULT_NOTIFY_CALLS))
        self.notify_only_if_enabled = bool(
            config.get(CONF_NOTIFY_ONLY_IF_ENABLED, DEFAULT_NOTIFY_ONLY_IF_ENABLED)
        )
        self.local_names = bool(config.get(CONF_NOTIFY_LOCAL_NAMES, False))
        self.messages = {
            KIND_ADHAN: config.get(CONF_NOTIFY_MESSAGE) or DEFAULT_NOTIFY_MESSAGE,
            KIND_IQAMAH: config.get(CONF_NOTIFY_IQAMAH_MESSAGE) or DEFAULT_NOTIFY_IQAMAH_MESSAGE,
            KIND_REMINDER: config.get(CONF_NOTIFY_REMINDER_MESSAGE)
            or DEFAULT_NOTIFY_REMINDER_MESSAGE,
            KIND_DAILY: config.get(CONF_NOTIFY_DAILY_MESSAGE) or DEFAULT_NOTIFY_DAILY_MESSAGE,
        }
        self.reminder = int(config.get(CONF_NOTIFY_REMINDER) or 0)
        self.daily_time: time | None = _parse_time(config.get(CONF_NOTIFY_DAILY_TIME))
        self.notify_stats = RunStats()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------

    @property
    def notify_configured(self) -> bool:
        """Whether the notification has somewhere to go."""
        return bool(self.notify_entities or self.notify_script)

    async def async_setup(self, rules: list[ConfigSubentry]) -> None:
        """Validate the actions of the rules and of the notification.

        A rule whose actions are not valid (an integration removed...) is
        kept, without script: the error is in the log and the diagnostics.
        """
        for subentry in rules:
            rule = PrayerRule.from_subentry(subentry)
            try:
                rule.script = await async_build_script(
                    self.hass, rule.actions, f"{self.location} · {rule.name}", True
                )
            except (HomeAssistantError, ValueError, vol.Invalid) as err:
                rule.stats.last_error = f"Invalid actions: {err}"
                _LOGGER.error(
                    "Muslim Calendar: the actions of %s (%s) are not valid: %s",
                    rule.name,
                    self.location,
                    err,
                )
            self.rules.append(rule)
        if self.notify_actions:
            try:
                self.notify_script = await async_build_script(
                    self.hass,
                    self.notify_actions,
                    f"{self.location} · notification",
                    False,
                )
            except (HomeAssistantError, ValueError, vol.Invalid) as err:
                self.notify_stats.last_error = f"Invalid action: {err}"
                _LOGGER.error(
                    "Muslim Calendar: the notification action of %s is not valid: %s",
                    self.location,
                    err,
                )

    # ------------------------------------------------------------------
    # Times
    # ------------------------------------------------------------------

    def _times(
        self, prayer: str, kind: str, offset: int = 0
    ) -> list[tuple[datetime, datetime]]:
        """(time of the prayer, time of the moment) of a moment of a prayer,
        yesterday, today and tomorrow (and the coming Fridays for Jumu'a)."""
        coordinator = self.coordinator
        day, settings, data = coordinator.day, coordinator.settings, coordinator.data
        if day is None or settings is None or data is None:
            return []
        if prayer == JUMUA:
            if kind == KIND_IQAMAH:
                return []
            bases = list(data.get("jumua_times", []))
        else:
            bases = [times[prayer] for times in (day.yesterday, day.times, day.tomorrow)]
        shift = timedelta(0)
        if kind == KIND_IQAMAH:
            if prayer not in PRAYERS:
                return []
            shift = timedelta(minutes=settings.iqamah.get(prayer, 10))
        elif kind in (KIND_OFFSET, KIND_REMINDER):
            shift = timedelta(minutes=offset)
        return [(at, at + shift) for at in bases]

    def _enabled(self, prayer: str) -> bool:
        """The switch of the adhan of the prayer (Shuruq has none)."""
        if prayer not in ADHAN_PRAYERS:
            return True
        return self.coordinator.call_enabled(prayer, KIND_ADHAN)

    @callback
    def on_tick(self, last: datetime, now: datetime) -> None:
        """Run what is due since the last tick (``last`` excluded)."""

        def due(at: datetime) -> bool:
            return last < at <= now

        for rule in self.rules:
            for prayer_time, at in self._times(rule.prayer, rule.moment, rule.offset):
                if due(at):
                    self._run_rule(rule, prayer_time, at)
        if not self.notify_configured:
            return
        for call in sorted(self.notify_calls):
            prayer, kind = call.rsplit("_", 1)
            for prayer_time, at in self._times(prayer, kind):
                if due(at):
                    self._notify(prayer, kind, prayer_time, at)
            if self.reminder and kind == KIND_ADHAN:
                for prayer_time, at in self._times(prayer, KIND_REMINDER, -self.reminder):
                    if due(at):
                        self._notify(prayer, KIND_REMINDER, prayer_time, at)
        if self.daily_time is not None:
            tz = self.coordinator.time_zone()
            local = now.astimezone(tz)
            for date in (local.date() - timedelta(days=1), local.date()):
                at = datetime.combine(date, self.daily_time, tzinfo=tz)
                if due(at):
                    self._notify_daily(at)

    # ------------------------------------------------------------------
    # Variables
    # ------------------------------------------------------------------

    def variables(
        self,
        prayer: str,
        kind: str,
        at: datetime,
        offset: int = 0,
        moment: datetime | None = None,
    ) -> dict[str, Any]:
        """Variables of the actions and messages of a moment of a prayer:
        ``time`` is the time of the prayer, ``at`` the time of the moment
        (the iqamah, or the prayer moved by the offset)."""
        coordinator = self.coordinator
        tz = coordinator.time_zone()
        upcoming: dict[str, Any] | None = None
        if coordinator.day is not None and coordinator.settings is not None:
            nxt = calc.next_prayer(coordinator.day, coordinator.settings, at)
            upcoming = {
                "prayer": nxt["key"],
                "name": names.prayer_name(nxt["key"], self.language),
                "time": nxt["time"].astimezone(tz),
            }
        return {
            "prayer": prayer,
            "prayer_name": names.prayer_name(prayer, self.language),
            "prayer_label": names.prayer_label(prayer, self.language, self.local_names),
            "kind": kind,
            "offset": offset,
            "time": at.astimezone(tz),
            "at": (moment or at).astimezone(tz),
            "location": self.location,
            "adhan_enabled": self._enabled(prayer),
            "hijri_date": self._hijri_date(at),
            "next_prayer": upcoming,
        }

    def _hijri_date(self, at: datetime) -> str | None:
        """The Hijri date at a time: it changes at Maghrib or at midnight."""
        coordinator = self.coordinator
        day, settings, data = coordinator.day, coordinator.settings, coordinator.data
        if day is None or settings is None or not data:
            return None
        local = at.astimezone(coordinator.time_zone()).date()
        by_date = {
            day.today - timedelta(days=1): day.yesterday,
            day.today: day.times,
            day.today + timedelta(days=1): day.tomorrow,
        }
        times = by_date.get(local)
        if (
            times is not None
            and settings.day_start == calc.DAY_START_MAGHRIB
            and at >= times["maghrib"]
        ):
            local += timedelta(days=1)
        info = data.get("hijri_by_day", {}).get(local)
        if info is None:
            info = calc.hijri_info(local, settings.hijri_offset, settings.month_starts)
        return names.hijri_date(info["day"], info["month"], info["year"], self.language)

    # ------------------------------------------------------------------
    # Rules
    # ------------------------------------------------------------------

    @callback
    def _run_rule(self, rule: PrayerRule, prayer_time: datetime, at: datetime) -> None:
        if rule.script is None:
            return
        if rule.only_if_enabled and not self._enabled(rule.prayer):
            _LOGGER.debug("%s: the adhan of %s is off, skipped", rule.name, rule.prayer)
            return
        offset = rule.offset if rule.moment == KIND_OFFSET else 0
        variables = self.variables(rule.prayer, rule.moment, prayer_time, offset, at)
        self.hass.async_create_background_task(
            self._async_run_rule(rule, variables),
            f"{DOMAIN} action {self.location} {rule.name}",
        )

    async def _async_run_rule(self, rule: PrayerRule, variables: dict[str, Any]) -> None:
        assert rule.script is not None
        rule.stats.runs += 1
        rule.stats.last_run = dt_util.utcnow()
        context = Context()
        _log_entry(
            self.hass,
            rule.name,
            f"ran at {variables['prayer_name']} ({variables['kind']})",
            context,
        )
        try:
            await rule.script.async_run(variables, context)
        except Exception as err:  # noqa: BLE001 - never stop the other actions
            rule.stats.errors += 1
            rule.stats.last_error = f"{type(err).__name__}: {err}"
            _LOGGER.warning("Muslim Calendar: %s failed: %s", rule.name, err)

    # ------------------------------------------------------------------
    # Notification
    # ------------------------------------------------------------------

    @callback
    def _notify(
        self, prayer: str, kind: str, prayer_time: datetime, at: datetime
    ) -> None:
        if self.notify_only_if_enabled and not self._enabled(prayer):
            return
        offset = -self.reminder if kind == KIND_REMINDER else 0
        variables = self.variables(prayer, kind, prayer_time, offset, at)
        variables["minutes"] = self.reminder
        self._send(kind, variables)

    @callback
    def _notify_daily(self, at: datetime) -> None:
        coordinator = self.coordinator
        day = coordinator.day
        if day is None:
            return
        tz = coordinator.time_zone()
        local = at.astimezone(tz).date()
        times = {
            day.today - timedelta(days=1): day.yesterday,
            day.today: day.times,
            day.today + timedelta(days=1): day.tomorrow,
        }.get(local, day.times)
        variables = self.variables("fajr", KIND_DAILY, times["fajr"])
        variables["hijri_date"] = self._hijri_date(times["fajr"])
        variables["times"] = [
            {
                "prayer": prayer,
                "name": names.prayer_name(prayer, self.language),
                "label": names.prayer_label(prayer, self.language, self.local_names),
                "time": times[prayer].astimezone(tz),
            }
            for prayer in DAY_TIMES
        ]
        self._send(KIND_DAILY, variables)

    @callback
    def _send(self, kind: str, variables: dict[str, Any]) -> None:
        try:
            message = Template(self.messages[kind], self.hass).async_render(
                variables, parse_result=False
            )
        except TemplateError as err:
            self.notify_stats.errors += 1
            self.notify_stats.last_error = f"Template: {err}"
            _LOGGER.warning("Muslim Calendar: message of the notification: %s", err)
            return
        self.hass.async_create_background_task(
            self._async_send(message, variables),
            f"{DOMAIN} notification {self.location}",
        )

    async def _async_send(self, message: str, variables: dict[str, Any]) -> None:
        """Send the message; a failure is tried again, a few seconds later."""
        self.notify_stats.runs += 1
        self.notify_stats.last_run = dt_util.utcnow()
        for attempt in range(1, NOTIFY_ATTEMPTS + 1):
            try:
                await self._async_deliver(message, variables)
            except Exception as err:  # noqa: BLE001 - any error of the service
                self.notify_stats.errors += 1
                self.notify_stats.last_error = f"{type(err).__name__}: {err}"
                if attempt == NOTIFY_ATTEMPTS:
                    _LOGGER.warning(
                        "Muslim Calendar: notification of %s not sent after %s attempts: %s",
                        self.location,
                        NOTIFY_ATTEMPTS,
                        err,
                    )
                    return
                _LOGGER.debug("Notification failed (%s), trying again", err)
                await asyncio.sleep(NOTIFY_RETRY_SECONDS)
            else:
                return

    async def _async_deliver(self, message: str, variables: dict[str, Any]) -> None:
        if self.notify_entities:
            await self.hass.services.async_call(
                "notify",
                "send_message",
                {ATTR_ENTITY_ID: self.notify_entities, "message": message},
                blocking=True,
            )
        if self.notify_script is not None:
            await self.notify_script.async_run({**variables, "message": message}, Context())

    def diagnostics(self) -> dict[str, Any]:
        """Rules and notification, without the actions themselves."""
        return {
            "rules": [
                {
                    "name": rule.name,
                    "prayer": rule.prayer,
                    "moment": rule.moment,
                    "offset": rule.offset,
                    "only_if_adhan_enabled": rule.only_if_enabled,
                    "actions": len(rule.actions),
                    "valid": rule.script is not None,
                    **rule.stats.as_dict(),
                }
                for rule in self.rules
            ],
            "notification": {
                "configured": self.notify_configured,
                "entities": len(self.notify_entities),
                "action": self.notify_script is not None,
                "calls": sorted(self.notify_calls),
                "reminder": self.reminder,
                "daily_time": self.daily_time.isoformat() if self.daily_time else None,
                **self.notify_stats.as_dict(),
            },
        }


def _parse_time(value: Any) -> time | None:
    if not value:
        return None
    try:
        return time.fromisoformat(str(value))
    except ValueError:
        return None


def _log_entry(hass: HomeAssistant, name: str, message: str, context: Context) -> None:
    """An entry in the logbook, when it is loaded."""
    if "logbook" not in hass.config.components:
        return
    from homeassistant.components.logbook import async_log_entry  # noqa: PLC0415

    async_log_entry(hass, name, message, DOMAIN, context=context)
