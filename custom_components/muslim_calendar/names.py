"""Names of Hijri months and Islamic events in the languages of the integration.

They are used for the states of the Hijri date, next months and events
sensors and for the calendar, in the language chosen in the options.
Attributes keep the English names, so that automations don't depend on it.
"""

from __future__ import annotations

NAMES_LANGUAGES = ("en", "ar", "fr", "id")
DEFAULT_NAMES_LANGUAGE = "en"

MONTHS: dict[str, tuple[str, ...]] = {
    "en": (
        "Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Akhir",
        "Jumada al-Awwal", "Jumada al-Akhir", "Rajab", "Sha'ban",
        "Ramadan", "Shawwal", "Dhu al-Qa'dah", "Dhu al-Hijjah",
    ),
    "ar": (
        "محرم", "صفر", "ربيع الأول", "ربيع الآخر",
        "جمادى الأولى", "جمادى الآخرة", "رجب", "شعبان",
        "رمضان", "شوال", "ذو القعدة", "ذو الحجة",
    ),
    "fr": (
        "Mouharram", "Safar", "Rabi al-Awwal", "Rabi al-Akhir",
        "Joumada al-Oula", "Joumada al-Akhira", "Rajab", "Chaabane",
        "Ramadan", "Chawwal", "Dhou al-Qi'da", "Dhou al-Hijja",
    ),
    "id": (
        "Muharram", "Safar", "Rabiulawal", "Rabiulakhir",
        "Jumadilawal", "Jumadilakhir", "Rajab", "Syakban",
        "Ramadan", "Syawal", "Zulkaidah", "Zulhijah",
    ),
}

# Suffix of a Hijri year, and the calendar summary of a month start.
ERA = {"en": "AH", "ar": "هـ", "fr": "H", "id": "H"}
MONTH_START = {
    "en": "Start of {month}",
    "ar": "بداية {month}",
    "fr": "Début de {month}",
    "id": "Awal {month}",
}

# By English name (the name in const.ISLAMIC_EVENTS and ISLAMIC_PERIODS).
EVENTS: dict[str, dict[str, str]] = {
    "Islamic New Year": {"ar": "رأس السنة الهجرية", "fr": "Nouvel an hégirien", "id": "Tahun Baru Islam"},
    "Ashura": {"ar": "عاشوراء", "fr": "Achoura", "id": "Asyura"},
    "Mawlid al-Nabi": {"ar": "المولد النبوي", "fr": "Mawlid", "id": "Maulid Nabi"},
    "Al-Isra wal-Miraj": {"ar": "الإسراء والمعراج", "fr": "Isra et Mi'raj", "id": "Isra Mikraj"},
    "Laylat al-Barahah": {"ar": "ليلة النصف من شعبان", "fr": "Nuit du milieu de Chaabane", "id": "Nisfu Syakban"},
    "First Day of Ramadan": {"ar": "أول رمضان", "fr": "Début du Ramadan", "id": "Awal Ramadan"},
    "Last 10 Nights of Ramadan": {"ar": "العشر الأواخر من رمضان", "fr": "Dix dernières nuits du Ramadan", "id": "Sepuluh malam terakhir Ramadan"},
    "Laylat al-Qadr": {"ar": "ليلة القدر", "fr": "Laylat al-Qadr", "id": "Lailatulqadar"},
    "Eid al-Fitr": {"ar": "عيد الفطر", "fr": "Aïd al-Fitr", "id": "Idulfitri"},
    "10 Most Blessed Days": {"ar": "العشر الأوائل من ذي الحجة", "fr": "Dix premiers jours de Dhou al-Hijja", "id": "Sepuluh hari pertama Zulhijah"},
    "Day of Arafat": {"ar": "يوم عرفة", "fr": "Jour d'Arafat", "id": "Hari Arafah"},
    "Eid al-Adha": {"ar": "عيد الأضحى", "fr": "Aïd al-Adha", "id": "Iduladha"},
    # Additional events (2.5), each enabled in the options.
    "Tasua": {"ar": "تاسوعاء", "fr": "Tasu'a", "id": "Tasua"},
    "Day of Tarwiyah": {"ar": "يوم التروية", "fr": "Jour de Tarwiya", "id": "Hari Tarwiyah"},
    "Days of Tashriq": {"ar": "أيام التشريق", "fr": "Jours de Tachriq", "id": "Hari Tasyrik"},
    "White Days": {"ar": "الأيام البيض", "fr": "Jours blancs", "id": "Ayyamul Bidh"},
    "Monday Fast": {"ar": "صيام الاثنين", "fr": "Jeûne du lundi", "id": "Puasa Senin"},
    "Thursday Fast": {"ar": "صيام الخميس", "fr": "Jeûne du jeudi", "id": "Puasa Kamis"},
    "Six Days of Shawwal": {"ar": "ست من شوال", "fr": "Six jours de Chawwal", "id": "Puasa Syawal"},
    "Odd Night": {"ar": "ليلة وتر", "fr": "Nuit impaire", "id": "Malam ganjil"},
}


def _lang(lang: str) -> str:
    return lang if lang in NAMES_LANGUAGES else DEFAULT_NAMES_LANGUAGE


def month_name(month: int, lang: str) -> str:
    """Name of a Hijri month (1 to 12)."""
    return MONTHS[_lang(lang)][month - 1]


def hijri_date(day: int, month: int, year: int, lang: str) -> str:
    """A Hijri date: ``21 Jumada al-Akhir 1448`` in English (as in version 2.0),
    with the era in the other languages: ``21 جمادى الآخرة 1448 هـ``."""
    lang = _lang(lang)
    text = f"{day} {month_name(month, lang)} {year}"
    return text if lang == "en" else f"{text} {ERA[lang]}"


def event_name(name: str, lang: str) -> str:
    """Name of an event from its English name."""
    return EVENTS.get(name, {}).get(_lang(lang), name)


def month_start(month: int, lang: str) -> str:
    """Calendar summary of the first day of a month."""
    lang = _lang(lang)
    return MONTH_START[lang].format(month=month_name(month, lang))


# Names of the prayers (3.0), for the messages and the variables of the
# actions at a prayer: ``prayer_name`` and ``prayer_label`` (icon and name).
PRAYER_NAMES: dict[str, dict[str, str]] = {
    "en": {
        "fajr": "Fajr", "shuruq": "Shuruq", "dhuhr": "Dhuhr", "asr": "Asr",
        "maghrib": "Maghrib", "isha": "Isha", "jumua": "Jumu'a",
    },
    "ar": {
        "fajr": "الفجر", "shuruq": "الشروق", "dhuhr": "الظهر", "asr": "العصر",
        "maghrib": "المغرب", "isha": "العشاء", "jumua": "الجمعة",
    },
    "fr": {
        "fajr": "Fajr", "shuruq": "Chourouq", "dhuhr": "Dhuhr", "asr": "Asr",
        "maghrib": "Maghrib", "isha": "Isha", "jumua": "Jumu'a",
    },
    "id": {
        "fajr": "Subuh", "shuruq": "Terbit", "dhuhr": "Zuhur", "asr": "Asar",
        "maghrib": "Magrib", "isha": "Isya", "jumua": "Jumat",
    },
}
PRAYER_ICONS = {
    "fajr": "🌌", "shuruq": "🌅", "dhuhr": "☀️", "asr": "🌤️",
    "maghrib": "🌇", "isha": "🌙", "jumua": "🕌",
}
# Names used in Indonesia and Malaysia, added in brackets when the option
# "local names" of the notification is on (as in many households).
LOCAL_PRAYER_NAMES = {"fajr": "Subuh", "dhuhr": "Zuhur", "isha": "Isya"}


def prayer_name(prayer: str, lang: str) -> str:
    """Name of a prayer (or of Shuruq) in a language of the names."""
    return PRAYER_NAMES[_lang(lang)].get(prayer, prayer.title())


def prayer_label(prayer: str, lang: str, local_names: bool = False) -> str:
    """Icon and name of a prayer: ``🌌 Fajr``, or ``🌌 Fajr (Subuh)``."""
    name = prayer_name(prayer, lang)
    local = LOCAL_PRAYER_NAMES.get(prayer)
    if local_names and local and local != name:
        name = f"{name} ({local})"
    return f"{PRAYER_ICONS.get(prayer, '🕌')} {name}"
