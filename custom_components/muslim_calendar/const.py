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

# Version 2.5: one entry, one subentry per location.
# Shared settings, in entry.options: one Hijri calendar for the household.
CONF_EXTRA_EVENTS = "extra_events"
# Disliked (makruh) fasts: day of doubt, Friday or Saturday alone.
CONF_MAKRUH_FASTS = "makruh_fasts"
DEFAULT_MAKRUH_FASTS = True
# Location settings, in the data of each subentry.
SUBENTRY_LOCATION = "location"
CONF_NAME = "name"
CONF_JUMUA_TIME = "jumua_time"
# Stored by the migration to 2.1: entities and device of an entry of 2.4
# keep their unique IDs (``muslim_calendar_<key>`` or ``<old entry id>_<key>``)
# and device. Locations added later use their subentry ID.
CONF_UNIQUE_ID_PREFIX = "unique_id_prefix"
CONF_DEVICE_IDENTIFIER = "device_identifier"
DEFAULT_TITLE = "Muslim Calendar"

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
    {
        "Al-Isra wal-Miraj",
        "Laylat al-Barahah",
        "Laylat al-Qadr",
        "Last 10 Nights of Ramadan",
        "Odd Night",
    }
)

# Additional events, each enabled in the shared options (2.5).
# key: (month or None for every month, first day, last day, name, arabic).
EXTRA_TASUA = "tasua"
EXTRA_TARWIYAH = "tarwiyah"
EXTRA_TASHRIQ = "tashriq"
EXTRA_WHITE_DAYS = "white_days"
EXTRA_MONDAY_THURSDAY = "monday_thursday"
EXTRA_SIX_SHAWWAL = "six_shawwal"
EXTRA_ODD_NIGHTS = "odd_nights"
EXTRA_EVENTS = (
    EXTRA_TASUA,
    EXTRA_TARWIYAH,
    EXTRA_TASHRIQ,
    EXTRA_WHITE_DAYS,
    EXTRA_MONDAY_THURSDAY,
    EXTRA_SIX_SHAWWAL,
    EXTRA_ODD_NIGHTS,
)
# Single days of the year are on by default; what comes back every week or
# month would fill the calendar, so it is off.
DEFAULT_EXTRA_EVENTS = (EXTRA_TASUA, EXTRA_TARWIYAH, EXTRA_TASHRIQ)
EXTRA_DAY_EVENTS: dict[str, list[tuple[int | None, int, int, dict[str, str]]]] = {
    EXTRA_TASUA: [(1, 9, 9, {"name": "Tasua", "arabic": "تاسوعاء"})],
    EXTRA_TARWIYAH: [(12, 8, 8, {"name": "Day of Tarwiyah", "arabic": "يوم التروية"})],
    EXTRA_TASHRIQ: [(12, 11, 13, {"name": "Days of Tashriq", "arabic": "أيام التشريق"})],
    EXTRA_WHITE_DAYS: [(None, 13, 15, {"name": "White Days", "arabic": "الأيام البيض"})],
    EXTRA_SIX_SHAWWAL: [(10, 2, 30, {"name": "Six Days of Shawwal", "arabic": "ست من شوال"})],
    # Laylat al-Qadr already marks the 27th.
    EXTRA_ODD_NIGHTS: [
        (9, day, day, {"name": "Odd Night", "arabic": "ليلة وتر"})
        for day in (21, 23, 25, 29)
    ],
}
# Weekdays (Monday is 0): the Sunnah fasts.
WEEKDAY_EVENTS = {
    0: {"name": "Monday Fast", "arabic": "صيام الاثنين"},
    3: {"name": "Thursday Fast", "arabic": "صيام الخميس"},
}

# Events over a range of Hijri days: (month, first day, last day).
ISLAMIC_PERIODS = (
    (9, 21, 30, {"name": "Last 10 Nights of Ramadan", "arabic": "العشر الأواخر من رمضان"}),
    (12, 1, 10, {"name": "10 Most Blessed Days", "arabic": "العشر ذي الحجة"}),
)


# Fired on the bus at each adhan and iqamah (2.5).
EVENT_PRAYER = "muslim_calendar_prayer"
KIND_ADHAN = "adhan"
KIND_IQAMAH = "iqamah"
JUMUA = "jumua"
# Jumu'a stays the "current" one this long after it starts.
JUMUA_DURATION_MINUTES = 60

# Version 2.7: adhan switches, one per prayer and location. The adhan event
# says whether its switch is on (``adhan_enabled``), for the blueprint.
ADHAN_PRAYERS = (*PRAYERS, JUMUA)
# On Fridays the adhan of Dhuhr already fires: the Jumu'a one is off.
ADHAN_DEFAULT_OFF = frozenset({JUMUA})
ATTR_ADHAN_ENABLED = "adhan_enabled"

# Version 2.7: sentences of the local Assist agent, written by the
# integration in <config>/custom_sentences/<language>/ (shared option).
CONF_ASSIST_SENTENCES = "assist_sentences"
DEFAULT_ASSIST_SENTENCES = True

# Version 2.7: the integration plays the adhan itself. Settings of each
# location (section "Adhan" of its form). No player: nothing is played.
CONF_ADHAN_PLAYERS = "adhan_players"
# Media of the adhan, as the media selector returns them: a list of
# {"media_content_id": ..., "media_content_type": ...} (a single dict in
# 2.7.0), one picked at random each time. Each prayer may have its own
# (2.7.1: "adhan_media_<prayer>"), the default one otherwise.
CONF_ADHAN_MEDIA = "adhan_media"
CONF_ADHAN_MEDIA_FAJR = "adhan_media_fajr"
# Call at the iqamah (2.7.1), with a switch per prayer.
CONF_IQAMAH_MEDIA = "iqamah_media"
ATTR_IQAMAH_ENABLED = "iqamah_enabled"


def adhan_media_key(prayer: str) -> str:
    """Key of the media of the adhan of a prayer."""
    return f"adhan_media_{prayer}"

# Volume of the adhan in percent; 0 keeps the volume of the player.
CONF_ADHAN_VOLUME = "adhan_volume"
DEFAULT_ADHAN_VOLUME = 0
# The volume is set back when the adhan ends, or after this long.
ADHAN_MAX_SECONDS = 420

# Version 3.0: other players paused during the adhan (section "Adhan"),
# and played again when it ends when ``adhan_resume`` is on.
CONF_ADHAN_PAUSE_PLAYERS = "adhan_pause_players"
CONF_ADHAN_RESUME = "adhan_resume"
DEFAULT_ADHAN_RESUME = False

# Version 3.0: actions at a prayer. Each rule is a subentry of the type
# "prayer_action": a location (subentry ID), a prayer, a moment (adhan,
# iqamah, or minutes before or after the prayer) and the actions to run.
SUBENTRY_ACTION = "prayer_action"
CONF_RULE_LOCATION = "location_id"
CONF_RULE_PRAYER = "prayer"
CONF_RULE_MOMENT = "moment"
CONF_RULE_OFFSET = "offset"
CONF_RULE_ONLY_IF_ENABLED = "only_if_adhan_enabled"
CONF_RULE_ACTIONS = "actions"
SHURUQ = "shuruq"
# Prayers a rule may follow: Shuruq has no adhan, but it is the time to open
# the shutters or to turn the lights of the dawn off.
RULE_PRAYERS = ("fajr", SHURUQ, "dhuhr", "asr", "maghrib", "isha", JUMUA)
KIND_OFFSET = "offset"
RULE_MOMENTS = (KIND_ADHAN, KIND_IQAMAH, KIND_OFFSET)
RULE_OFFSET_MIN = -120
RULE_OFFSET_MAX = 120
DEFAULT_RULE_OFFSET = -15

# Version 3.0: text notification of each location (section "Notification").
CONF_NOTIFY_ENTITIES = "notify_entities"
CONF_NOTIFY_ACTION = "notify_action"
# Calls notified: "<prayer>_adhan" or "<prayer>_iqamah".
CONF_NOTIFY_CALLS = "notify_calls"
CONF_NOTIFY_ONLY_IF_ENABLED = "notify_only_if_adhan_enabled"
CONF_NOTIFY_MESSAGE = "notify_message"
CONF_NOTIFY_IQAMAH_MESSAGE = "notify_iqamah_message"
CONF_NOTIFY_LOCAL_NAMES = "notify_local_names"
CONF_NOTIFY_REMINDER = "notify_reminder"
CONF_NOTIFY_REMINDER_MESSAGE = "notify_reminder_message"
CONF_NOTIFY_DAILY_TIME = "notify_daily_time"
CONF_NOTIFY_DAILY_MESSAGE = "notify_daily_message"
NOTIFY_CALLS = (
    *(f"{prayer}_{KIND_ADHAN}" for prayer in ADHAN_PRAYERS),
    *(f"{prayer}_{KIND_IQAMAH}" for prayer in PRAYERS),
)
# The five adhans; not Jumu'a: Dhuhr already sounds on Fridays.
DEFAULT_NOTIFY_CALLS = tuple(f"{prayer}_{KIND_ADHAN}" for prayer in PRAYERS)
DEFAULT_NOTIFY_ONLY_IF_ENABLED = True
DEFAULT_NOTIFY_MESSAGE = "🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}"
DEFAULT_NOTIFY_IQAMAH_MESSAGE = "🕌 Iqamah · {{ prayer_label }} · {{ at.strftime('%H:%M') }}"
DEFAULT_NOTIFY_REMINDER_MESSAGE = (
    "⏳ {{ prayer_label }} · {{ time.strftime('%H:%M') }} (−{{ minutes }} min)"
)
DEFAULT_NOTIFY_DAILY_MESSAGE = (
    "🕌 {{ hijri_date }}\n"
    "{% for t in times %}{{ t.label }} · {{ t.time.strftime('%H:%M') }}\n{% endfor %}"
)
# A notification that fails is sent again, this many times, this far apart.
NOTIFY_ATTEMPTS = 3
NOTIFY_RETRY_SECONDS = 10
