# Muslim Calendar

Home Assistant integration for Islamic prayer times, the Hijri calendar, Islamic events and the Qibla direction. 100% local calculation: no internet service is called.

It ships with its own Lovelace card, loaded automatically: no resource to add by hand.

📖 **User guide**: [Français](docs/fr/README.md) · [English](docs/en/README.md) ·
[Bahasa Indonesia](docs/id/README.md) · [العربية](docs/ar/README.md)

## Features

- **Prayer times** of the day and of tomorrow, with 15 calculation methods and custom angles
- **Asr**: Shafi'i, Maliki, Hanbali or Hanafi
- **Adjustments** per prayer (+/- minutes) and **iqamah** delays
- **Several locations in one entry**: home, a person or a phone (times and time zone follow its position), or custom coordinates on a map; each with its own device and settings
- **Next prayer** with a countdown, updated every minute
- **Imsak**, **Tahajjud** (last third of the current night)
- **Makruh times** (after sunrise, before noon, before sunset), updated every minute
- **Hijri date** (Umm al-Qura), with an offset of ±2 days for countries following the moon sighting
- **Hijri month** sensor for automations (`ramadan`, `shawwal`…), shown in the language of Home Assistant
- **Month and event names** in English, Arabic, French or Indonesian
- **Islamic events** and **Hijri month starts**, as sensors and as a native **calendar**, with optional additional events (Tasu'a, Tarwiyah, Tashriq, white days, Mondays and Thursdays, six days of Shawwal, odd nights)
- **Prayer events** at each adhan and iqamah (`muslim_calendar_prayer` and event entities), and **Jumu'a**
- **Fasting** (recommended and forbidden days, with the coming ones), **Ramadan** and **sacred nights** binary sensors, and **iftar and imsak countdowns** every day
- **Adhan**: played by the integration on the players of each location, several adhans picked at random, one set per prayer, a call at the iqamah, a volume, and a switch per prayer; other players (a TV) paused during the adhan and resumed after it
- **Actions at a prayer**: rules that run actions (lights, shutters, scenes, scripts) at the adhan, at the iqamah or some minutes before or after a prayer, Shuruq included, without any automation
- **Text notification** at the adhan and the iqamah (`notify` entities or an action of your own), with a reminder before the prayer and the times of the day in one message
- **Assist**: "at what time is Asr?", "when does Ramadan start?", with the local agent (English, French, Indonesian, Arabic) or an AI agent
- **Actions** `get_times` (timetable of a day, a month or a year), `get_hijri` and `play_adhan`
- **Qibla direction**
- **Card**: prayer times, next prayer, timeline with the makruh times, Ramadan countdowns and fasting, Hijri date, next events, Qibla compass, and printable timetables of the month and of Ramadan
- Configured from the UI, in English, French, Indonesian and Arabic (partly in German, Spanish, Italian, Malay, Turkish, Chinese, Urdu and Persian)

## Installation

### HACS (recommended)

1. HACS → ⋮ → Custom repositories → add `https://github.com/lunarok/muslim_calendar` as **Integration**
2. Download **Muslim Calendar**, then restart Home Assistant
3. Settings → Devices & services → Add integration → **Muslim Calendar**

Requires Home Assistant 2025.12 or later.

### Coming from the Prayer Horizon Card

The card of [lovelace_muslim_calendar](https://github.com/lunarok/lovelace_muslim_calendar) is now part of this integration. After updating, **remove the Prayer Horizon Card from HACS** (and its Lovelace resource if you added one by hand). Dashboards using `custom:prayer-horizon-card` keep working.

## Card

![Muslim Calendar card](assets/card.png)

Edit a dashboard → **Add card** → **Muslim Calendar**, and set everything in the visual editor:

- **Location**: since 2.5 each location (Home, Me…) has its own device; pick the one the card shows. Put two cards side by side to follow home and a phone.
- **Times shown**: Imsak, Sunrise and Tahajjud can be added or removed; the iqamah can show under each prayer; on Fridays, Jumu'a replaces Dhuhr (the time set for the location, else Dhuhr).
- **Timeline of the day**: 24 hours with the prayers, now, and the three makruh times hatched (sunrise, zenith, sunset), as set for the location. A line tells when a makruh time is on, until when. Tap the timeline to see the time of a prayer or of a makruh time (handy on a phone).
- **Header**: the location, and its time zone when it differs from Home Assistant (`Jakarta · UTC+7` when travelling). The Qibla sits in the row of the Hijri date (`show_qibla: false` hides it).
- **Ramadan**: during Ramadan (or every day with `ramadan_mode: on`), the day of Ramadan, a countdown to the iftar or the imsak, the times of both, and the sacred night (Laylat al-Qadr, last ten nights…).
- **Fasting**: outside Ramadan, a line when fasting is recommended today or tomorrow (Monday, white days, Arafat…, with the imsak of tomorrow), forbidden (Eids, Tashriq) or disliked (if counted in the settings).
- **Month view**: the button next to the clock (or `view: month`) shows the timetable of the month, with the Hijri date, Fridays and today marked, previous and next month, and a **Print** button (A4, one page). The **Ramadan** button shows the timetable from the 1st to the last day of Ramadan, with the corrections of sightings. The times come from the action `get_times`, exactly as the sensors compute them. Printing works from a browser; the mobile app may not open the print dialog.
- **Sizes**: compact (one row of times, the next prayer), normal, or large for a wall tablet. On a wide column, the times go on one row by themselves.

The card follows the language of Home Assistant (English, French, Indonesian and Arabic in full) and its theme. It finds the entities of the location by themselves, even when they are renamed.

```yaml
type: custom:muslim-calendar-card
device: <device id>        # location (one device per location): the first one by default
view: day                  # day, month or ramadan (printable timetables)
size: normal               # compact, normal or large (tablet)
times: [fajr, shuruq, dhuhr, asr, maghrib, isha]  # also: imsak, tahajjud
show_iqamah: false         # iqamah under each prayer
show_jumua: true           # Jumu'a instead of Dhuhr on Fridays
show_location: false       # name of the location at the top
show_clock: true
show_timeline: true        # timeline of the day
show_makruh: true          # makruh times on the timeline, and the one now
show_fasting: true         # recommended or forbidden fast, today and tomorrow
ramadan_mode: auto         # auto (during Ramadan), on (every day) or off
show_events: true
events_count: 2            # 1 to 5
show_qibla: true
```

Dashboards still using `custom:prayer-horizon-card` keep working, but that name is only kept for compatibility: edit the card in YAML and replace `type: custom:prayer-horizon-card` with `type: custom:muslim-calendar-card` (same options) to get the visual editor.

## Settings

There is one **Muslim Calendar** entry and one **location** per place (Add location on the integration page): home, a person who travels, a relative in another city. Each location has its own device, entities and settings (menu ⋮ → Reconfigure). **Configure** changes the settings shared by all the locations: language of names, Hijri date offset, start of the Hijri day and additional events. The integration reloads to apply a change.

Entries of 2.4 and earlier become locations of a single entry when updating to 2.5: unique IDs, entity IDs, devices and attributes are kept, and the shared settings are those of the first entry.

| Setting of a location | Description | Default |
|---|---|---|
| Name | Name of the location and of its device | Name of the location chosen |
| Location | Home, a person, a phone (followed live), or custom coordinates | Home |
| Calculation method | See below | Umm al-Qura |
| Asr | Shafi'i (shadow = 1×) or Hanafi (shadow = 2×) | Shafi'i |
| High latitudes | Bound for Fajr and Isha when the night is short: middle of the night, seventh of the night or twilight angle. In the polar circles the times of the closest day with a sunrise and a sunset are used | Middle of the night |
| Fajr / Isha angle | Only with the custom method | 18° |
| Adjustments | Minutes added to each prayer | 0 |
| Imsak | Minutes before Fajr | 10 |
| Iqamah | Minutes between adhan and iqamah | 10 (Maghrib, Isha: 5) |
| Jumu'a time | Time of the Friday prayer at your mosque | Time of Dhuhr |
| Makruh times | Length of the tulu, istiwa and ghurub slots | 20, 10, 15 min |
| Adhan | Players, adhans, call at the iqamah, volume, other players to pause (see [Adhan](#adhan)) | Nothing played |
| Notification | Targets, calls, messages, reminder, times of the day (see [Notification](#notification)) | Nothing sent |

| Shared setting | Description | Default |
|---|---|---|
| Language of names | Hijri months, events and calendar: English, Arabic, French or Indonesian | Language of Home Assistant (English for entries created before 2.2) |
| Hijri date offset | Days added to the Umm al-Qura date (−2 to +2) | 0 |
| Hijri day starts at | Maghrib (the Hijri date changes at sunset, nights start the evening before) or midnight | Maghrib (midnight for entries created before 2.3) |
| Count disliked fasts | Day of doubt, Friday or Saturday alone shown as makruh by the Fasting forbidden sensor | On |
| Additional events | Tasu'a, Day of Tarwiyah, Days of Tashriq, white days, Mondays and Thursdays, six days of Shawwal, odd nights of the last ten | The first three |

### Calculation methods

| Key | Method |
|---|---|
| `isna` | North America (ISNA), 15° / 15° |
| `moonsighting` | Moonsighting Committee Worldwide, 18° / 18° with seasonal adjustments; Dhuhr +5 min, Maghrib +3 min |
| `mwl` | Muslim World League, 18° / 17° |
| `makkah` | Umm al-Qura, Makkah, 18.5° / 90 min |
| `egypt` | Egyptian General Authority of Survey, 19.5° / 17.5° |
| `karachi` | University of Islamic Sciences, Karachi, 18° / 18° |
| `kuwait` | Kuwait, 18° / 17.5° (`koc` is migrated to it) |
| `qatar` | Qatar, 18° / 90 min |
| `dubai` | Dubai, 18.2° / 18.2° |
| `singapore` | Singapore (MUIS), 20° / 18° |
| `jakim` | Malaysia (JAKIM), 20° / 18° |
| `kemenag` | Indonesia (Kemenag), 20° / 18° |
| `france` | France (UOIF), 12° / 12° |
| `france_15` | France, 15° / 15° |
| `france_18` | France, 18° / 18° |
| `turkey` | Turkey (Diyanet), 18° / 17° with its adjustments |
| `algeria` | Algeria, 18° / 17° |
| `tunisia` | Tunisia, 18° / 18° |
| `morocco` | Morocco, 19° / 17°, Dhuhr and Maghrib +5 min |
| `russia` | Russia (Spiritual Administration of Muslims), 16° / 15° |
| `tehran` | Institute of Geophysics, University of Tehran, 17.7° / 14°, Maghrib at 4.5° |
| `jafari` | Shia Ithna Ashari, 16° / 14°, Maghrib at 4° |
| `london` | ISNA 15° / 15°, kept for entries created with “London” (the LUMB publishes a timetable, not angles) |
| `custom` | Your Fajr and Isha angles |

Official timetables often add a few minutes of precaution (ihtiyat), and mosques their own offsets: use the adjustments to match yours. Asr in some mosque timetables is a few minutes later than the position of the sun gives; the Asr adjustment covers it.

### Start of the months after the moon sighting

The Hijri date is calculated (Umm al-Qura). The **Hijri date offset** shifts every month. When a month starts on another day than calculated, for example Ramadan announced a day later, set that month only with the action `muslim_calendar.set_month_start`:

```yaml
action: muslim_calendar.set_month_start
data:
  hijri_year: 1448
  hijri_month: 9        # Ramadan
  date: "2027-02-09"    # 1 Ramadan; leave out to go back to the calculation
```

The correction applies to every location. Other months keep the calculation. If the month before ends up with a 31st day, set its start too: meanwhile its 30th day is shown twice.

## Entities

Entity names follow the language of Home Assistant. The states of the Hijri date, next months and events sensors and the calendar use the **language of names** chosen in the options; their attributes stay in English, so automations should test attributes or the **Hijri month** sensor. Arabic names are always in the attributes (`hijri_date_arabic`, `hijri_month_arabic`, `next_event_arabic`).

| Entity | State | Attributes |
|---|---|---|
| Fajr, Shuruq, Dhuhr, Asr, Maghrib, Isha | time of today | `local_time` (`HH:MM` in the time zone of the location), `time_zone` |
| Iqamah Fajr … Isha | time of today | `local_time`, `time_zone` |
| Imsak | a few minutes before Fajr (option) | `local_time`, `time_zone` |
| Tahajjud | last third of the current night | |
| Next prayer | `Fajr` … `Isha` | `next_prayer_key`, `next_prayer_name`, `next_prayer_time`, `next_prayer_timestamp`, `next_prayer_minutes_until`, `next_prayer_iqamah`, `time_zone` |
| Next prayer time | `HH:MM` | |
| Tomorrow Imsak | time of tomorrow | |
| Tomorrow prayers | Fajr of tomorrow | `Fajr` … `Isha` |
| Hijri date, Tomorrow Hijri date | `21 Jumada al-Akhir 1448` (or `21 جمادى الآخرة 1448 هـ`…) | `hijri_day`, `hijri_month`, `hijri_month_full`, `hijri_month_key`, `hijri_year`, `hijri_date_full`, `hijri_month_arabic`, `hijri_date_arabic` |
| Hijri month | `muharram` … `dhu_al_hijjah`, displayed translated | `hijri_month`, `hijri_day`, `hijri_year` |
| Next months | next Hijri month | `next_month_name`, `month_<month>` (start dates) |
| Events | next event | `next_event_name`, `next_event_date`, `next_event_hijri`, `next_event_arabic`, `next_event_start`, `next_event_end`, `next_event_night`, `event_<event>` |
| Makruh time (binary sensor) | `on` in a makruh slot | `current` (`tulu`, `istiwa`, `ghurub` or none), `tulu_start` … `ghurub_end` (ISO) |
| Minutes until iftar, Minutes until imsak | minutes until the next Maghrib and imsak, every day | `time`, `date`, `ramadan`, `recommended`, `reasons`, `forbidden` |
| Fasting forbidden (binary sensor) | `on` on the two Eids and the days of Tashriq; with *Count disliked fasts*, also on the day of doubt and a Friday or Saturday fasted alone (`kind`: `makruh`) | `reason`, `kind`, `tomorrow`, `tomorrow_reason`, `next_date`, `next_reason`, `upcoming` |
| Jumu'a | next Friday prayer (time set, or Dhuhr) | |
| Fasting recommended (binary sensor) | `on` when fasting today is a Sunnah | `reasons`, `forbidden`, `forbidden_reason`, `tomorrow`, `tomorrow_reasons`, `tomorrow_forbidden` |
| Ramadan (binary sensor) | `on` in Ramadan (from Maghrib of the eve when the day starts at Maghrib) | `day`, `last_ten_nights`, `fasting_today`, `fasting_day`, `fasting_tomorrow` |
| Sacred night (binary sensor) | `on` from Maghrib to Fajr of a sacred night | `name`, `arabic`, `start`, `end`, `nights` |
| Adhan, Iqamah (event) | last adhan or iqamah | `event_type` (`fajr` … `isha`, `jumua`), `time`, `adhan_enabled` (adhan) |
| Adhan Fajr … Isha, Adhan Jumua (switch) | `on` when the adhan of the prayer is played (Jumu'a off by default: Dhuhr already plays on Fridays); kept after a restart | |
| Iqamah call Fajr … Isha (switch) | `on` when the call at the iqamah is played (when the location has one) | |
| Qibla direction | degrees from North | `qibla_degrees`, `qibla_cardinal` |
| Islamic events (calendar) | events and month starts, any range; nights from Maghrib to Fajr when the day starts at Maghrib | |

## Adhan

In the settings of a location (⋮ → **Reconfigure**), the **Adhan** section sets:

- **Players**: where the adhan plays. Empty: nothing plays, the prayer events still fire.
- **Adhan**: one or several audio files picked from your media (for example *My media*, the `media/` folder); one is picked at random at each adhan. No adhan ships with the integration.
- **Adhan of Fajr** … **Adhan of Jumu'a**: the adhans of one prayer, for example a Fajr adhan with *as-salatu khayrun min an-nawm*. Empty: the adhans above.
- **Call at the iqamah**: played at the iqamah of each prayer whose **Iqamah call** switch is on. Empty: nothing at the iqamah.
- **Volume**: set for the adhan, then set back when it ends (at the latest after 7 minutes). 0 keeps the volume of the player.

At the adhan of a prayer whose **Adhan** switch is on, it plays on every player at once. A player that supports announcements (Sonos, Music Assistant, ESPHome, Google Cast…) pauses its music and resumes it by itself; any other player that is playing is paused first and stays paused: Home Assistant has no generic way to resume it.

- **Other players to pause** (3.0): each one that is playing (a TV, another speaker) is paused during the adhan. **Resume them after the adhan** plays them again when it ends (at the latest after 7 minutes); otherwise they stay paused.

The switches turn an adhan or an iqamah call off from a dashboard or an automation (guests, holidays, Fajr in a bedroom). The action `muslim_calendar.play_adhan` (`device_id`, `prayer`, `kind`: `adhan` or `iqamah`) plays a call at once, whatever its switch, to test the settings.

## Actions at a prayer

**Add prayer action** on the integration page creates a rule (a subentry of the type `prayer_action`), changed or deleted from its ⋮ menu:

| Field | Description | Default |
|---|---|---|
| Name | Shown in the list, the logbook and the diagnostics | The prayer and the moment, such as `Maghrib · adhan` or `Isha +30 min` |
| Location | The location whose times the rule follows | The first one |
| Prayer | Fajr, Shuruq, Dhuhr, Asr, Maghrib, Isha or Jumu'a | Maghrib |
| When | At the adhan, at the iqamah (the five prayers), or before or after the prayer | At the adhan |
| Offset | Minutes from the adhan, −120 to +120, with "before or after the prayer": −15 is 15 minutes before, 30 is 30 minutes after | −15 |
| Only when the adhan of the prayer is on | The adhan switch of the prayer also mutes the rule (Shuruq has no switch) | On |
| Actions | The editor of the actions of scripts: actions, conditions, delays… | |

The actions run with `homeassistant.helpers.script` (parallel mode), in the background, at the minute of the moment: they never delay the adhan. Each top-level action gets `continue_on_error: true` unless it sets it, so a failing action is logged without stopping the next ones, the other rules, the adhan or the notification. Nothing runs for a moment that passed while Home Assistant was stopped, or before a reload of the entry. A rule whose location was removed doesn't run (a warning is logged). Diagnostics give, for each rule, its runs, errors, last run and last error; each run is written in the logbook under the name of the rule.

Variables of the templates of the actions and of the messages:

| Variable | Value |
|---|---|
| `prayer` | `fajr`, `shuruq`, `dhuhr`, `asr`, `maghrib`, `isha`, `jumua` |
| `prayer_name` | Name in the language of the names (`Maghrib`, `المغرب`, `Magrib`) |
| `prayer_label` | Icon and name: `🌌 Fajr`, `☀️ Dhuhr`, `🌤️ Asr`, `🌇 Maghrib`, `🌙 Isha`, `🌅 Shuruq`, `🕌 Jumu'a`; with the local names of the notification, `🌌 Fajr (Subuh)`, `☀️ Dhuhr (Zuhur)`, `🌙 Isha (Isya)` |
| `kind` | `adhan`, `iqamah` or `offset` (notification: also `reminder`, `daily`) |
| `offset` | Minutes of the offset, 0 otherwise |
| `time` | Time of the prayer (the adhan), a datetime in the time zone of the location |
| `at` | Time of the moment: the iqamah, or the prayer moved by the offset |
| `location` | Name of the location |
| `adhan_enabled` | State of the adhan switch of the prayer (always true for Shuruq) |
| `hijri_date` | Hijri date at that time (it changes at Maghrib when the day starts at Maghrib) |
| `next_prayer` | The prayer after it: `prayer`, `name`, `time` |

```yaml
# Rule "Isha +30 min": terrace lights off
- action: light.turn_off
  target:
    entity_id: light.terrace
```

**Shutters and curtains driven by the sun.** Many installations drive their covers with an integration that follows the sun, such as Adaptive Cover Pro. A direct `cover.close_cover` is seen there as a **manual override**, which stops the automatic control for a while. In a rule, go through that integration instead: turn its automatic control off then close the covers (and turn it back on at Fajr or Shuruq), press its "apply position" button, or call a script of your own that does it:

```yaml
# Rule "Maghrib · adhan"
- action: switch.turn_off            # automatic control of the covers
  target:
    entity_id: switch.living_room_covers_automatic_control
- action: cover.close_cover
  target:
    entity_id: cover.living_room
# Rule "Shuruq · adhan"
- action: switch.turn_on
  target:
    entity_id: switch.living_room_covers_automatic_control
```

Entity names depend on the integration of your covers.

## Notification

The **Notification** section of a location sends a text message. Nothing is sent without a target, so locations of earlier versions are unchanged.

| Setting | Description | Default |
|---|---|---|
| Notification entities | `notify` entities, sent with `notify.send_message` (Telegram since `telegram_bot` has notify entities, mobile app…) | None |
| Or an action | An action of your own (a script with its own retries, `telegram_bot.send_message` with options); the text is in `message`, with the variables above | None |
| When | The adhan of each prayer and Jumu'a, the iqamah of each prayer | The adhans of the five prayers (not Jumu'a: Dhuhr already sounds on Fridays) |
| Only when the adhan of the prayer is on | Uses the adhan switch, for the adhan, the iqamah and the reminder | On |
| Add the Indonesian and Malay names | `prayer_label` becomes `🌌 Fajr (Subuh)`, `☀️ Dhuhr (Zuhur)`, `🌙 Isha (Isya)` | Off |
| Message at the adhan | A template | `🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}` |
| Message at the iqamah | A template | `🕌 Iqamah · {{ prayer_label }} · {{ at.strftime('%H:%M') }}` |
| Reminder before the adhan | Minutes before each adhan chosen, 0 for none | 0 |
| Message of the reminder | A template; `minutes` is the reminder | `⏳ {{ prayer_label }} · {{ time.strftime('%H:%M') }} (−{{ minutes }} min)` |
| Times of the day at | A time to send the times of the day | None |
| Message of the times of the day | A template; `times` lists `prayer`, `name`, `label`, `time` from Fajr to Isha | The Hijri date, then one line per time |

The message is sent in the background, without delaying the adhan. When the service raises an error it is tried again, 3 attempts 10 seconds apart. Messages equal to the default ones are not stored, so they follow the defaults of later versions. Targets are redacted from the diagnostics, which give the number of messages, errors and the last error.

## Assist

Muslim Calendar answers four questions, in the language of the question (English, French, Indonesian or Arabic; English otherwise), for every location:

| Question | Intent |
|---|---|
| "At what time is Asr?" (the next one: tomorrow's when today's is past; also imsak, sunrise, Jumu'a) | `MuslimCalendarPrayerTime` |
| "What is the next prayer?" | `MuslimCalendarNextPrayer` |
| "What is the Hijri date?" | `MuslimCalendarHijriDate` |
| "When does Ramadan start?" (Eids, Arafat, Islamic New Year, Ashura, Mawlid, Isra and Mi'raj, mid-Sha'ban, Laylat al-Qadr) | `MuslimCalendarNextEvent` |

An **AI agent** (OpenAI, Anthropic, Google…) with the Assist API gets them as tools: nothing to set. The **local agent** of Home Assistant only knows the sentences of the files in `custom_sentences/`; Home Assistant offers no other way for a custom integration to add sentences. So with the option **Assist sentences** (on by default), the integration writes `custom_sentences/<language>/muslim_calendar.yaml` for `en`, `fr`, `id` and `ar`, updates them at each start, and removes them when the option is turned off or the integration is removed. To change the sentences, remove the first line of a file (`# Managed by Muslim Calendar`): it is then yours and never touched again.

## Prayer events and actions

At each adhan and iqamah of a location, the integration fires `muslim_calendar_prayer` with `entry_id`, `subentry_id`, `device_id`, `location`, `prayer` (`fajr` … `isha`, `jumua` on Friday at the Jumu'a time), `kind` (`adhan` or `iqamah`), `time` and, for an adhan, `adhan_enabled` (its switch); the event entities **Adhan** and **Iqamah** of the location fire too. Nothing fires for a time that passed while Home Assistant was stopped.

`muslim_calendar.get_times` returns, for one location (`device_id`) or all of them, the times of `days` days (1 to 366) from `date` (today by default): `fajr`, `shuruq`, `dhuhr`, `asr`, `maghrib`, `isha`, `imsak`, `iqamah`, `jumua` on Fridays (local `HH:MM`), `hijri` and `hijri_date`.

`muslim_calendar.get_hijri` returns the Hijri date of `date` (today by default), its events and whether fasting is recommended, with the shared settings (offset, corrected months).

```yaml
action: muslim_calendar.get_times
data:
  device_id: <device of the location>   # optional: every location
  date: "2027-02-01"
  days: 28
response_variable: timetable
```

## Automation examples

```yaml
automation:
  - alias: "Adhan"
    triggers:
      - trigger: state
        entity_id: event.home_adhan
        not_from: unavailable
    actions:
      - action: notify.notify
        data:
          message: "It is time for {{ trigger.to_state.attributes.event_type }}"

  - alias: "Next prayer in 15 minutes"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.muslim_calendar_next_prayer
        attribute: next_prayer_minutes_until
        below: 15
    actions:
      - action: notify.notify
        data:
          message: >-
            {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_name') }}
            in {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_minutes_until') }} minutes

  - alias: "Ramadan lights"
    triggers:
      - trigger: state
        entity_id: sensor.muslim_calendar_hijri_month
        to: ramadan
    actions:
      - action: light.turn_on
        target:
          entity_id: light.lantern

  - alias: "First day of Ramadan"
    triggers:
      - trigger: calendar
        event: start
        entity_id: calendar.muslim_calendar_islamic_events
    conditions:
      - condition: template
        value_template: "{{ is_state_attr('sensor.muslim_calendar_events', 'next_event_name', 'First Day of Ramadan') }}"
    actions:
      - action: notify.notify
        data:
          message: "Ramadan Mubarak!"
```

Entity IDs depend on the name of your location (device); check them in Settings → Entities.

## Development

```
custom_components/muslim_calendar/
├── __init__.py       # Setup (one coordinator per location), migration
├── calculations.py   # Prayer times, Hijri calendar, events, Qibla (no Home Assistant)
├── coordinator.py    # Hourly calculation, minute clock, prayer events, live location
├── config_flow.py    # Config, options (shared) and location (subentry) flows
├── entity.py, sensor.py, binary_sensor.py, calendar.py, event.py
├── diagnostics.py    # Settings in effect, rounded coordinates
├── services.py       # Actions set_month_start, get_times, get_hijri (services.yaml)
├── frontend.py       # Serves and loads the card
├── www/              # Built card (do not edit)
├── brand/            # Icons (Home Assistant 2026.3+), drawn from assets/icon.svg
└── translations/
card/                 # Card sources (TypeScript, Lit)
tests/
```

```bash
pip install -r requirements_test.txt && python -m pytest
cd card && npm ci && npm run typecheck && npm run build
```

The built card is committed: CI checks it matches the sources.

### Releasing

HACS installs Muslim Calendar from GitHub releases. In the pull request of the
release, bump `version` in `custom_components/muslim_calendar/manifest.json`
and `card/package.json` and add the notes in `docs/releases/vX.Y.Z.md`. Once
it is merged into `main`, the **Release** workflow starts by itself (since
3.0: a push to `main` that changes `manifest.json`): it checks the version is
new, runs the full validation and creates the tag and the release with those
notes. When the version already has a release, it stops without error. It can
still be run by hand (Actions → **Release** → **Run workflow**, tick « draft »
to review the notes first).

## Credits

- [adhanpy](https://github.com/alphahm/adhanpy): prayer times
- [hijridate](https://github.com/dralshehri/hijridate): Hijri calendar (Umm al-Qura)
