"""Assist (2.7): questions on prayer times, the Hijri date and events.

Four intents are registered when the integration starts:

- ``MuslimCalendarPrayerTime``: "at what time is Asr?" The next time of the
  prayer (tomorrow's when today's is past), for each location;
- ``MuslimCalendarNextPrayer``: "what is the next prayer?";
- ``MuslimCalendarHijriDate``: "what is the Hijri date?";
- ``MuslimCalendarNextEvent``: "when does Ramadan start?".

An AI conversation agent (OpenAI, Anthropic, Google...) gets them as tools
with the Assist API. The local agent of Home Assistant only matches the
sentences of the files in ``<config>/custom_sentences/<language>/``: Home
Assistant gives custom integrations no other way to add sentences. So the
integration writes its own file there, ``muslim_calendar.yaml``, for the
languages it speaks (shared option ``assist_sentences``, on by default). The
file starts with a marker line: a file without it was written or changed by
the user and is never touched.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import intent
from homeassistant.util import dt as dt_util

from . import names
from .const import DOMAIN, JUMUA

_LOGGER = logging.getLogger(__name__)

INTENT_PRAYER_TIME = "MuslimCalendarPrayerTime"
INTENT_NEXT_PRAYER = "MuslimCalendarNextPrayer"
INTENT_HIJRI_DATE = "MuslimCalendarHijriDate"
INTENT_NEXT_EVENT = "MuslimCalendarNextEvent"
INTENTS = (INTENT_PRAYER_TIME, INTENT_NEXT_PRAYER, INTENT_HIJRI_DATE, INTENT_NEXT_EVENT)

# Languages of the answers and of the sentence files.
LANGUAGES = ("en", "fr", "id", "ar")
SENTENCES_DIR = Path(__file__).parent / "sentences"
SENTENCES_FILE = "muslim_calendar.yaml"
# First line of the files written by the integration.
MARKER = "# Managed by Muslim Calendar"

ASSIST_PRAYERS = ("imsak", "fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha", JUMUA)

# Slot value -> English name of the event (const.ISLAMIC_EVENTS).
ASSIST_EVENTS = {
    "ramadan": "First Day of Ramadan",
    "eid_al_fitr": "Eid al-Fitr",
    "eid_al_adha": "Eid al-Adha",
    "arafat": "Day of Arafat",
    "islamic_new_year": "Islamic New Year",
    "ashura": "Ashura",
    "mawlid": "Mawlid al-Nabi",
    "isra_miraj": "Al-Isra wal-Miraj",
    "laylat_al_baraah": "Laylat al-Barahah",
    "laylat_al_qadr": "Laylat al-Qadr",
}

PRAYER_NAMES: dict[str, dict[str, str]] = {
    "en": {
        "imsak": "Imsak", "fajr": "Fajr", "shuruq": "sunrise", "dhuhr": "Dhuhr",
        "asr": "Asr", "maghrib": "Maghrib", "isha": "Isha", JUMUA: "Jumu'a",
    },
    "fr": {
        "imsak": "l'imsak", "fajr": "Fajr", "shuruq": "le lever du soleil",
        "dhuhr": "Dhohr", "asr": "Asr", "maghrib": "Maghrib", "isha": "Icha",
        JUMUA: "la Joumou'a",
    },
    "id": {
        "imsak": "Imsak", "fajr": "Subuh", "shuruq": "Terbit", "dhuhr": "Zuhur",
        "asr": "Asar", "maghrib": "Magrib", "isha": "Isya", JUMUA: "salat Jumat",
    },
    "ar": {
        "imsak": "الإمساك", "fajr": "الفجر", "shuruq": "الشروق", "dhuhr": "الظهر",
        "asr": "العصر", "maghrib": "المغرب", "isha": "العشاء", JUMUA: "صلاة الجمعة",
    },
}

TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "day_times": "Today: {times}.",
        "ramadan_start": "Ramadan starts on {date}, in {days} days.",
        "prayer_time": "{prayer} is at {times}.",
        "tomorrow": "{time} tomorrow",
        "friday": "{time} on Friday {date}",
        "at_location": "{time} in {location}",
        "next_prayer": "The next prayer is {prayer} at {time}, in {duration}.",
        "hijri_date": "Today is {date}.",
        "event_day": "{event} is on {date}, in {days} days.",
        "event_evening": "{event} starts on the evening of {date} at {time}, in {days} days.",
        "event_today": "{event} is today.",
        "event_tonight": "{event} starts tonight at {time}.",
        "event_now": "{event} is under way, until {date}.",
        "ramadan_now": "It is Ramadan: today is day {day} of the fast.",
        "event_none": "No date found for {event}.",
        "no_location": "Muslim Calendar has no location yet.",
        "minutes": "{m} minutes",
        "hours": "{h} h {m:02d}",
    },
    "fr": {
        "day_times": "Aujourd'hui : {times}.",
        "ramadan_start": "Le Ramadan commence le {date}, dans {days} jours.",
        "prayer_time": "{prayer} est à {times}.",
        "tomorrow": "{time} demain",
        "friday": "{time} vendredi {date}",
        "at_location": "{time} à {location}",
        "next_prayer": "La prochaine prière est {prayer} à {time}, dans {duration}.",
        "hijri_date": "Nous sommes le {date}.",
        "event_day": "{event} est le {date}, dans {days} jours.",
        "event_evening": "{event} commence le {date} au soir à {time}, dans {days} jours.",
        "event_today": "{event}, c'est aujourd'hui.",
        "event_tonight": "{event} commence ce soir à {time}.",
        "event_now": "{event} est en cours, jusqu'au {date}.",
        "ramadan_now": "Nous sommes en Ramadan : c'est le jour {day} du jeûne.",
        "event_none": "Je ne trouve pas de date pour {event}.",
        "no_location": "Muslim Calendar n'a pas encore de lieu.",
        "minutes": "{m} minutes",
        "hours": "{h} h {m:02d}",
    },
    "id": {
        "day_times": "Hari ini: {times}.",
        "ramadan_start": "Ramadan dimulai {date}, {days} hari lagi.",
        "prayer_time": "{prayer} pukul {times}.",
        "tomorrow": "{time} besok",
        "friday": "{time} hari Jumat {date}",
        "at_location": "{time} di {location}",
        "next_prayer": "Salat berikutnya {prayer} pukul {time}, {duration} lagi.",
        "hijri_date": "Hari ini {date}.",
        "event_day": "{event} jatuh pada {date}, {days} hari lagi.",
        "event_evening": "{event} dimulai {date} malam pukul {time}, {days} hari lagi.",
        "event_today": "{event} hari ini.",
        "event_tonight": "{event} dimulai malam ini pukul {time}.",
        "event_now": "{event} sedang berlangsung, sampai {date}.",
        "ramadan_now": "Sekarang bulan Ramadan: hari ini puasa ke-{day}.",
        "event_none": "Tanggal {event} tidak ditemukan.",
        "no_location": "Muslim Calendar belum memiliki lokasi.",
        "minutes": "{m} menit",
        "hours": "{h} jam {m} menit",
    },
    "ar": {
        "day_times": "اليوم: {times}.",
        "ramadan_start": "يبدأ رمضان يوم {date}، بعد {days} يومًا.",
        "prayer_time": "{prayer} الساعة {times}.",
        "tomorrow": "{time} غدًا",
        "friday": "{time} يوم الجمعة {date}",
        "at_location": "{time} في {location}",
        "next_prayer": "الصلاة القادمة {prayer} الساعة {time}، بعد {duration}.",
        "hijri_date": "اليوم {date}.",
        "event_day": "{event} يوم {date}، بعد {days} يومًا.",
        "event_evening": "{event} تبدأ مساء {date} الساعة {time}، بعد {days} يومًا.",
        "event_today": "{event} اليوم.",
        "event_tonight": "{event} تبدأ الليلة الساعة {time}.",
        "event_now": "{event} جارية حتى {date}.",
        "ramadan_now": "نحن في رمضان: اليوم {day} من الصيام.",
        "event_none": "لم أجد تاريخًا لـ{event}.",
        "no_location": "لا يوجد موقع في Muslim Calendar بعد.",
        "minutes": "{m} دقيقة",
        "hours": "{h} ساعة و{m} دقيقة",
    },
}

GREGORIAN_MONTHS: dict[str, tuple[str, ...]] = {
    "en": (
        "January", "February", "March", "April", "May", "June", "July",
        "August", "September", "October", "November", "December",
    ),
    "fr": (
        "janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre",
    ),
    "id": (
        "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
        "Agustus", "September", "Oktober", "November", "Desember",
    ),
    "ar": (
        "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
        "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
    ),
}


def answer_language(language: str | None) -> str:
    """Language of the answer: that of the sentence, or English."""
    lang = (language or "en").split("-")[0].lower()
    return lang if lang in LANGUAGES else "en"


def gregorian_date(day: date, lang: str) -> str:
    """``18 February 2027`` in the language of the answer."""
    return f"{day.day} {GREGORIAN_MONTHS[lang][day.month - 1]} {day.year}"


def duration(minutes: int, lang: str) -> str:
    """``42 minutes`` or ``2 h 05``."""
    texts = TEXTS[lang]
    if minutes < 60:
        return texts["minutes"].format(m=minutes)
    return texts["hours"].format(h=minutes // 60, m=minutes % 60)


def hhmm(value: datetime) -> str:
    """Local time ``HH:MM``."""
    return dt_util.as_local(value).strftime("%H:%M")


@dataclass
class Location:
    """What the answers need from a location."""

    name: str
    data: dict[str, Any]


def _locations(hass: HomeAssistant) -> list[Location]:
    return [
        Location(coordinator.subentry.title, coordinator.data)
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
        for coordinator in entry.runtime_data.values()
        if coordinator.data is not None
    ]


def prayer_time_answer(
    locations: list[Location], prayer: str, now: datetime, lang: str
) -> str:
    """The next time of a prayer, for each location."""
    texts = TEXTS[lang]
    parts = []
    for location in locations:
        data = location.data
        if prayer == JUMUA:
            at: datetime = data["jumua"]
            text = hhmm(at)
            if at.date() != now.date():
                text = texts["friday"].format(time=text, date=gregorian_date(at.date(), lang))
        else:
            if prayer == "imsak":
                today, tomorrow = data["imsak"], data["tomorrow_imsak"]
            else:
                today = data["prayer_times"][prayer]
                tomorrow = data["tomorrow_prayer_times"][prayer]
            text = hhmm(today)
            if today <= now:
                text = texts["tomorrow"].format(time=hhmm(tomorrow))
        if len(locations) > 1:
            text = texts["at_location"].format(time=text, location=location.name)
        parts.append(text)
    return texts["prayer_time"].format(
        prayer=_capitalized(PRAYER_NAMES[lang][prayer]), times=", ".join(parts)
    )


def day_times_answer(location: Location, lang: str) -> str:
    """The times of today: ``Today: Fajr 06:58, sunrise 08:41...``."""
    times = location.data["prayer_times"]
    parts = [
        f"{PRAYER_NAMES[lang][key]} {hhmm(times[key])}"
        for key in ("fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha")
    ]
    separator = "، " if lang == "ar" else ", "
    return TEXTS[lang]["day_times"].format(times=separator.join(parts))


def next_prayer_answer(locations: list[Location], now: datetime, lang: str) -> str:
    """The next prayer of each location."""
    texts = TEXTS[lang]
    answers = []
    for location in locations:
        nxt = location.data["next_prayer"]
        minutes = max(0, int((nxt["time"] - now).total_seconds() + 59) // 60)
        time_text = hhmm(nxt["time"])
        if len(locations) > 1:
            time_text = texts["at_location"].format(time=time_text, location=location.name)
        answers.append(
            texts["next_prayer"].format(
                prayer=PRAYER_NAMES[lang][nxt["key"]],
                time=time_text,
                duration=duration(minutes, lang),
            )
        )
    return " ".join(answers)


def hijri_date_answer(location: Location, lang: str) -> str:
    """The Hijri date of now (it changes at Maghrib or at midnight)."""
    info = location.data["hijri_info"]
    return TEXTS[lang]["hijri_date"].format(
        date=names.hijri_date(info["day"], info["month"], info["year"], lang)
    )


def next_event_answer(location: Location, event: str, now: datetime, lang: str) -> str:
    """When the next event of a kind is, or since when it is under way."""
    texts = TEXTS[lang]
    name = ASSIST_EVENTS[event]
    label = _capitalized(names.event_name(name, lang))
    data = location.data
    if event == "ramadan" and data.get("ramadan"):
        return texts["ramadan_now"].format(day=data["hijri_info"]["day"])
    found = data["event_by_type"].get(name)
    if found is None:
        return texts["event_none"].format(event=label)
    start: datetime = found["start"]
    today = now.date()
    if found["all_day"]:
        first: date = start.date() if isinstance(start, datetime) else start
        if first <= today:
            last = found["end"]
            last = (last.date() if isinstance(last, datetime) else last) - timedelta(days=1)
            if last <= today:
                return texts["event_today"].format(event=label)
            return texts["event_now"].format(event=label, date=gregorian_date(last, lang))
        key = "ramadan_start" if event == "ramadan" else "event_day"
        return texts[key].format(
            event=label, date=gregorian_date(first, lang), days=(first - today).days
        )
    if start <= now:
        last = (found["end"] - timedelta(seconds=1)).date()
        return texts["event_now"].format(event=label, date=gregorian_date(last, lang))
    if start.date() == today:
        return texts["event_tonight"].format(event=label, time=hhmm(start))
    return texts["event_evening"].format(
        event=label,
        date=gregorian_date(start.date(), lang),
        time=hhmm(start),
        days=(start.date() - today).days,
    )


def _capitalized(text: str) -> str:
    return text[:1].upper() + text[1:]


class _Handler(intent.IntentHandler):
    """Base of the intents: the locations and the language of the answer."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        self.hass = hass

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Answer with speech."""
        slots = self.async_validate_slots(intent_obj.slots)
        lang = answer_language(intent_obj.language)
        locations = _locations(self.hass)
        if not locations:
            speech = TEXTS[lang]["no_location"]
        else:
            speech = self.answer(locations, slots, dt_util.now(), lang)
        response = intent_obj.create_response()
        response.async_set_speech(speech)
        return response

    def answer(
        self, locations: list[Location], slots: dict[str, Any], now: datetime, lang: str
    ) -> str:
        """The text of the answer."""
        raise NotImplementedError


class PrayerTimeHandler(_Handler):
    """At what time is a prayer."""

    intent_type = INTENT_PRAYER_TIME
    description = (
        "Gives the next time of an Islamic prayer (or of imsak, sunrise or the "
        "Friday prayer), for each location of Muslim Calendar"
    )
    slot_schema = {vol.Required("prayer"): vol.In(ASSIST_PRAYERS)}

    def answer(self, locations, slots, now, lang):  # noqa: D102
        return prayer_time_answer(locations, slots["prayer"]["value"], now, lang)


class NextPrayerHandler(_Handler):
    """The next prayer."""

    intent_type = INTENT_NEXT_PRAYER
    description = "Gives the next Islamic prayer, its time and the time left before it"

    def answer(self, locations, slots, now, lang):  # noqa: D102
        return next_prayer_answer(locations, now, lang)


class HijriDateHandler(_Handler):
    """The Hijri date."""

    intent_type = INTENT_HIJRI_DATE
    description = "Gives the Hijri (Islamic) date of today"

    def answer(self, locations, slots, now, lang):  # noqa: D102
        return hijri_date_answer(locations[0], lang)


class NextEventHandler(_Handler):
    """When an Islamic event is."""

    intent_type = INTENT_NEXT_EVENT
    description = (
        "Gives the date of the next Islamic event: start of Ramadan, Eids, "
        "Day of Arafat, Islamic New Year, Ashura, Mawlid, sacred nights"
    )
    slot_schema = {vol.Required("event"): vol.In(list(ASSIST_EVENTS))}

    def answer(self, locations, slots, now, lang):  # noqa: D102
        return next_event_answer(locations[0], slots["event"]["value"], now, lang)


def async_register_intents(hass: HomeAssistant) -> None:
    """Register the intents of Muslim Calendar."""
    for handler in (PrayerTimeHandler, NextPrayerHandler, HijriDateHandler, NextEventHandler):
        intent.async_register(hass, handler(hass))


# Sentence files of the local agent.


def sentence_path(config_dir: Path, lang: str) -> Path:
    """Where the sentences of a language go."""
    return config_dir / "custom_sentences" / lang / SENTENCES_FILE


def _is_managed(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as file:
            return file.readline().startswith(MARKER)
    except OSError:
        return False


def write_sentences(config_dir: Path) -> bool:
    """Write or update the sentence files; True when one changed.

    A file without the marker belongs to the user and is kept.
    """
    changed = False
    for lang in LANGUAGES:
        source = SENTENCES_DIR / f"{lang}.yaml"
        target = sentence_path(config_dir, lang)
        content = source.read_text(encoding="utf-8")
        if target.exists():
            if not _is_managed(target):
                _LOGGER.info("Muslim Calendar: %s was changed by hand, kept", target)
                continue
            if target.read_text(encoding="utf-8") == content:
                continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        changed = True
    return changed


def remove_sentences(config_dir: Path) -> bool:
    """Remove the sentence files written by the integration; True when one was."""
    changed = False
    for lang in LANGUAGES:
        target = sentence_path(config_dir, lang)
        if target.exists() and _is_managed(target):
            target.unlink()
            changed = True
            # Leave the folder of the language if it is now empty.
            try:
                target.parent.rmdir()
            except OSError:
                pass
    return changed


async def async_update_sentences(hass: HomeAssistant, enabled: bool) -> None:
    """Write or remove the sentence files, then reload the local agent."""
    config_dir = Path(hass.config.config_dir)
    job = write_sentences if enabled else remove_sentences
    if not await hass.async_add_executor_job(job, config_dir):
        return
    if hass.services.has_service("conversation", "reload"):
        await hass.services.async_call("conversation", "reload", {}, blocking=True)

