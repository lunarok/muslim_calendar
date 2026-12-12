"""Constants of the Muslim Calendar integration."""

from __future__ import annotations

DOMAIN = "muslim_calendar"
DEVICE_NAME = "Muslim Calendar"
DEVICE_MANUFACTURER = "Muslim Calendar"
DEVICE_MODEL = "Islamic Prayer Times"

# Configuration keys. They are the keys stored since version 1 of the entry:
# existing entries keep working without migration of their data.
CONF_LOCATION = "location"
CONF_LAT = "lat"
CONF_LON = "lon"
CONF_METHOD = "method"
CONF_FAJR_ANGLE = "fajr_angle"
CONF_ISHA_ANGLE = "isha_angle"
CONF_ASR_MADHAB = "asr_madhab"
CONF_HIJRI_OFFSET = "hijri_offset"
CONF_NAMES_LANGUAGE = "names_language"
CONF_TULU_OFFSET = "tulu_offset"
CONF_ISTIWA_OFFSET = "istiwa_offset"
CONF_GHURUB_OFFSET = "ghurub_offset"
CONF_IMSAK_OFFSET = "imsak_offset"
CONF_HIJRI_DAY_START = "hijri_day_start"
CONF_HIGH_LATITUDE_RULE = "high_latitude_rule"
# Start of Hijri months set by the action ``set_month_start``, after the
# crescent was sighted: {"1448-09": "2027-02-08"}. Kept in entry.data.
CONF_MONTH_STARTS = "month_starts"
# Stored by the migration to 1.3: True for the entry that owns the unique IDs
# of version 2.0 (``muslim_calendar_<key>``). Entries created later use IDs
# scoped by their entry ID, so that several entries can coexist.
CONF_LEGACY_IDS = "legacy_unique_ids"

LOCATION_CUSTOM = "custom"
DEFAULT_LAT = 47.4
DEFAULT_LON = -0.64

PRAYERS = ("fajr", "dhuhr", "asr", "maghrib", "isha")
# Times shown by the card and the prayer sensors, in the order of the day.
DAY_TIMES = ("fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha")

DEFAULT_ADJUST = 0
DEFAULT_IQAMAH = {"fajr": 10, "dhuhr": 10, "asr": 10, "maghrib": 5, "isha": 5}
DEFAULT_TULU = 20
DEFAULT_ISTIWA = 10
DEFAULT_GHURUB = 15
DEFAULT_ANGLE = 18.0
DEFAULT_METHOD = "makkah"
DEFAULT_IMSAK = 10

# When the Hijri day starts. In Islamic law the day starts at sunset
# (Maghrib); entries created before 2.3 keep midnight until changed.
DAY_START_MAGHRIB = "maghrib"
DAY_START_MIDNIGHT = "midnight"
HIJRI_DAY_STARTS = (DAY_START_MAGHRIB, DAY_START_MIDNIGHT)
DEFAULT_HIJRI_DAY_START = DAY_START_MAGHRIB


def adjust_key(prayer: str) -> str:
    """Return the config key of the adjustment of a prayer, in minutes."""
    return f"adjust_{prayer}"


def iqamah_key(prayer: str) -> str:
    """Return the config key of the iqamah delay of a prayer, in minutes."""
    return f"iqamah_{prayer}"


# Calculation methods. Labels are translated in translations/*.json
# under selector.method.
# ``koc`` was a duplicate of ``kuwait``: entries are migrated to it (1.4).
# ``london`` keeps the 15° angles it always used (ISNA), so that the times
# of existing entries don't move; its label says so.
METHOD_CUSTOM = "custom"
CALC_METHODS = (
    "isna",
    "moonsighting",
    "mwl",
    "makkah",
    "egypt",
    "karachi",
    "kuwait",
    "qatar",
    "dubai",
    "singapore",
    "jakim",
    "kemenag",
    "france",
    "france_15",
    "france_18",
    "turkey",
    "algeria",
    "tunisia",
    "morocco",
    "russia",
    "tehran",
    "jafari",
    "london",
    METHOD_CUSTOM,
)

# What to do when Fajr or Isha is very early or late (high latitudes in
# summer). Middle of the night is what adhanpy always applied before 2.4.
HIGH_LAT_MIDDLE = "middle_of_the_night"
HIGH_LAT_SEVENTH = "seventh_of_the_night"
HIGH_LAT_ANGLE = "twilight_angle"
HIGH_LATITUDE_RULES = (HIGH_LAT_MIDDLE, HIGH_LAT_SEVENTH, HIGH_LAT_ANGLE)
DEFAULT_HIGH_LATITUDE_RULE = HIGH_LAT_MIDDLE

MADHAB_SHAFI = "shafi"
MADHAB_HANAFI = "hanafi"
ASR_MADHABS = (MADHAB_SHAFI, MADHAB_HANAFI)

HIJRI_MONTHS_EN = {
    1: "Muharram", 2: "Safar", 3: "Rabi al-Awwal", 4: "Rabi al-Akhir",
    5: "Jumada al-Awwal", 6: "Jumada al-Akhir", 7: "Rajab", 8: "Sha'ban",
    9: "Ramadan", 10: "Shawwal", 11: "Dhu al-Qa'dah", 12: "Dhu al-Hijjah",
}

HIJRI_MONTH_KEYS = {
    1: "muharram", 2: "safar", 3: "rabi_al_awwal", 4: "rabi_al_akhir",
    5: "jumada_al_awwal", 6: "jumada_al_akhir", 7: "rajab", 8: "shaban",
    9: "ramadan", 10: "shawwal", 11: "dhu_al_qadah", 12: "dhu_al_hijjah",
}

# Events on one Hijri day. The English names are the states of the events
# sensor and the keys of its attributes: they stay in English so that
# automations keep working; the card translates them.
ISLAMIC_EVENTS = {
    (1, 1): {"name": "Islamic New Year", "arabic": "رأس السنة الهجرية"},
    (1, 10): {"name": "Ashura", "arabic": "عاشوراء"},
    (3, 12): {"name": "Mawlid al-Nabi", "arabic": "مولد النبي ﷺ"},
    (7, 27): {"name": "Al-Isra wal-Miraj", "arabic": "الإسراء والمعراج"},
    (8, 15): {"name": "Laylat al-Barahah", "arabic": "ليلة البَرَاءة"},
    (9, 1): {"name": "First Day of Ramadan", "arabic": "أول رمضان"},
    (9, 27): {"name": "Laylat al-Qadr", "arabic": "ليلة القدر"},
    (10, 1): {"name": "Eid al-Fitr", "arabic": "عيد الفطر"},
    (12, 9): {"name": "Day of Arafat", "arabic": "يوم عرفة"},
    (12, 10): {"name": "Eid al-Adha", "arabic": "عيد الأضحى"},
}

# Events that are a night: the night before the Gregorian day of the Hijri
# date (Laylat al-Qadr of the 27th starts at Maghrib of the 26th).
NIGHT_EVENTS = frozenset(
    {"Al-Isra wal-Miraj", "Laylat al-Barahah", "Laylat al-Qadr", "Last 10 Nights of Ramadan"}
)

# Events over a range of Hijri days: (month, first day, last day).
ISLAMIC_PERIODS = (
    (9, 21, 30, {"name": "Last 10 Nights of Ramadan", "arabic": "العشر الأواخر من رمضان"}),
    (12, 1, 10, {"name": "10 Most Blessed Days", "arabic": "العشر ذي الحجة"}),
)
