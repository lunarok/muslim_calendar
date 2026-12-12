# Muslim Calendar: user guide

🌐 [Français](../fr/README.md) · **English** · [Bahasa Indonesia](../id/README.md) · [العربية](../ar/README.md)

Muslim Calendar computes **prayer times**, the **Hijri date**, **Islamic
events** and the **Qibla direction** inside Home Assistant. Everything is
calculated locally: no internet service is called.

- [1. Installation](#1-installation)
- [2. Configuration](#2-configuration)
- [3. The card](#3-the-card)
- [4. Sensors](#4-sensors)
- [5. Language of Hijri names](#5-language-of-hijri-names)
- [6. Automations: the adhan and more](#6-automations-the-adhan-and-more)
- [7. Assist: ask your questions out loud](#7-assist-ask-your-questions-out-loud)
- [8. FAQ](#8-faq)

---

## 1. Installation

Muslim Calendar needs **Home Assistant 2025.12** or later.

1. Open **HACS** → ⋮ menu → **Custom repositories**.
2. Add `https://github.com/lunarok/muslim_calendar` with the type **Integration**.
3. Search for **Muslim Calendar**, click **Download**, then **restart Home
   Assistant**.
4. **Settings → Devices & services → Add integration → Muslim Calendar**.

The card ships with the integration and loads by itself.

> Were you using the **Prayer Horizon Card**? Remove it from HACS (and its
> Lovelace resource if you added one by hand). Dashboards using
> `custom:prayer-horizon-card` keep working.

## 2. Configuration

There is a single **Muslim Calendar** entry, with one **location** per
place you follow: your home, a person or a phone that travels with you, a
relative in another city... Add one with **Add location** on the integration
page. Each location has its own device, named after it (`sensor.home_fajr`,
`sensor.me_fajr`), and its own settings, changed from its menu ⋮ →
**Reconfigure**. **Configure** changes the settings shared by all the
locations: the language of names, the Hijri date (offset, start of the day,
months set after the sighting) and the additional events. The integration
reloads to apply a change.

> **Coming from 2.4 or earlier**: each entry becomes a location of the single
> entry, with its title, settings, device and entities. Entity IDs, unique
> IDs and attributes don't change. The shared settings are those of the
> first entry.

**Add prayer action** (3.0), on the same page, creates a rule that runs
actions at a prayer of a location (lights, shutters, TV…): see
[§ 6](#6-automations-the-adhan-and-more). The **Notification** section of a
location sends a text message at the adhan.

| Setting of a location | Advice |
|---|---|
| **Name** | for example *Home*, or your name for a phone; entities are named after it |
| **Location** | home, a person or a phone (times and Qibla follow its position and are recomputed as soon as it moves), or custom coordinates on the map |
| **Calculation method** | take the one of your mosque or of the official body of your country |
| **Asr** | Shafi'i, Maliki, Hanbali (shadow = 1×) or Hanafi (shadow = 2×, later) |
| **High latitudes** | bound for Fajr and Isha when the night is short: middle of the night (default, as in previous versions), seventh of the night or twilight angle. In the polar circles the times of the closest day with a sunrise and a sunset are used |
| **Fajr / Isha angle** | only with the « Custom » method |
| **Adjust the times** | minutes added to or removed from each prayer, to match your mosque's timetable |
| **Imsak** | minutes before Fajr (10 by default; 0, 15 or 20 depending on the mosque) |
| **Iqamah** | minutes between adhan and iqamah (10; 5 for Maghrib and Isha) |
| **Jumu'a time** | time of the Friday prayer at your mosque; empty: the time of Dhuhr |
| **Makruh times** | length of the slots after sunrise, before noon and before sunset |

| Shared setting (Configure) | Advice |
|---|---|
| **Language of month and event names** | see [§ 5](#5-language-of-hijri-names) |
| **Hijri date offset** | −2 to +2 days if your country follows the moon sighting |
| **Hijri day starts at** | **Maghrib** (default for new entries): the Hijri date changes at sunset and nights (Laylat al-Qadr, al-Bara'ah, al-Isra', last ten nights) start the evening before. **Midnight**: behaviour before 2.3, kept for existing entries |
| **Count disliked fasts** | on by default: the day of doubt and a Friday or a Saturday fasted alone are shown as makruh by the Fasting forbidden sensor. Schools differ on these days |
| **Additional events** | Tasu'a, Day of Tarwiyah and Days of Tashriq (on by default); white days, Mondays and Thursdays, six days of Shawwal and odd nights of the last ten (off by default, as they come back every week or month) |

Available methods (angles in the [README](../../README.md#calculation-methods)): `isna`, `moonsighting`, `mwl`, `makkah`, `egypt`, `karachi`, `kuwait`, `qatar`, `dubai`, `singapore`, `jakim`, `kemenag`, `france`, `france_15`, `france_18`, `turkey`, `algeria`, `tunisia`, `morocco`, `russia`, `tehran`, `jafari`, `london`, `custom`.

## 3. The card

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

## 4. Sensors

| Sensor | State | Useful for |
|---|---|---|
| Fajr, Shuruq, Dhuhr, Asr, Maghrib, Isha | today's time | triggering the adhan |
| Iqamah Fajr… Isha | iqamah time | reminder before the iqamah |
| Imsak | a few minutes before Fajr (set in the options, 10 by default) | suhur in Ramadan |
| Tahajjud | start of the last third of the night | waking up for the night prayer |
| Next prayer | `Fajr`… `Isha` | attributes `next_prayer_key`, `next_prayer_name`, `next_prayer_time`, `next_prayer_minutes_until`, `next_prayer_iqamah` |
| Next prayer time | `HH:MM` | display |
| Tomorrow Imsak, Tomorrow prayers | tomorrow's times | planning the alarm |
| Hijri date (and tomorrow's) | `21 Jumada al-Akhir 1448` | display; attributes `hijri_day`, `hijri_month`, `hijri_year`, `hijri_date_arabic`… |
| Hijri month | `ramadan`, `shawwal`… (displayed translated) | Ramadan automations |
| Next months | next Hijri month | attribute `month_<month>`: start date |
| Events | next event | attributes `next_event_name`, `next_event_date`, `event_<event>`; since 2.3 `next_event_start`, `next_event_end` (a night starts at Maghrib the evening before) and `next_event_night` |
| Makruh time (binary sensor) | on during a makruh time | attribute `current`: `tulu`, `istiwa` or `ghurub` |
| Qibla direction | degrees from North | |
| Islamic events (calendar) | events and month starts | Home Assistant calendar |
| Minutes until iftar, Minutes until imsak | minutes until the next Maghrib and the next imsak, every day | countdowns for Ramadan, Sunnah fasts and days made up; attributes `time`, `date`, `ramadan`, `recommended`, `reasons`, `forbidden` |
| Fasting forbidden (binary sensor) | on on the two Eids and the days of Tashriq (`kind`: `haram`); with the option *Count disliked fasts*, also on the day of doubt (30 Sha'ban) and on a Friday or a Saturday with no Sunnah of its own (`kind`: `makruh`) | attributes `reason`, `kind`, `tomorrow`, `next_date`, `next_reason`, `upcoming` (the coming forbidden days, about a year ahead) |
| Jumu'a | time of the next Friday prayer (the time set, or Dhuhr) | reminder on Friday |
| Fasting recommended (binary sensor) | on when fasting today is a Sunnah: Monday, Thursday, white days, Tasu'a, Ashura, first days of Dhu al-Hijjah, Arafat, six days of Shawwal | attributes `reasons`, `tomorrow`, `tomorrow_reasons`; off in Ramadan and on the days when fasting is forbidden (Eids, Tashriq) |
| Ramadan (binary sensor) | on during Ramadan, from Maghrib of the eve when the day starts at Maghrib | attributes `day`, `last_ten_nights`, `fasting_today`, `fasting_tomorrow` |
| Sacred night (binary sensor) | on from Maghrib to Fajr of Laylat al-Qadr, al-Bara'a, al-Isra, the last ten nights (and the odd nights if enabled) | attribute `name` |
| Adhan, Iqamah (event entities) | fire at each adhan and iqamah | attribute `event_type`: `fajr`… `isha`, `jumua` on Friday |

The times are real timestamps: use them directly in a « time » trigger
(`at: sensor.…_fajr`), with an offset if needed.

## 5. Language of Hijri names

The **Language of month and event names** setting picks the language of the
**state** of the Hijri date, Next months and Events sensors and of the
calendar: English, French, Arabic or Indonesian (default: the language of
Home Assistant). For example in Arabic: `21 جمادى الآخرة 1448 هـ`.

**Attributes** stay in English so that automations do not depend on the
language, and Arabic names are always in `hijri_date_arabic`,
`hijri_month_arabic` and `next_event_arabic`.

> In an automation, test the **Hijri month** sensor (`ramadan`) or the
> attributes, never the translated state of a date.

## 6. Automations: the adhan and more

Replace `muslim_calendar` with your device name in the IDs (Settings →
Entities). For an audio file, upload it in **Media → Local media** (the
`media/` folder of Home Assistant).

### Adhan played by the integration (2.7, no automation)

In the settings of the location (⋮ → **Reconfigure**), open the **Adhan**
section: choose the **players**, the **adhan** (and, if you wish, a
different **adhan of Fajr**) from your media, and a **volume** (0 keeps the
volume of the player; otherwise it is set back when the adhan ends).

Each field takes **several files**: one is picked at random each time, to
vary the calls. **Adhan of Fajr** … **Adhan of Jumu'a** give a prayer its
own adhans (the default ones otherwise), and **Call at the iqamah** plays
at the iqamah, with a switch **Iqamah call Fajr** … **Isha** per prayer.

Each prayer has a switch **Adhan Fajr** … **Adhan Isha** (and **Adhan
Jumua**, off by default since Dhuhr already plays on Fridays): turn one off
to skip that adhan, from a dashboard or an automation. To test, run the
action **Muslim Calendar: Play the adhan** (`muslim_calendar.play_adhan`).

A speaker that supports announcements (Sonos, Music Assistant, ESPHome,
Google Cast…) pauses its music and resumes it afterwards. Another player
that is playing is paused, and stays paused.

Since 3.0, lights, shutters, TV and notification are set in the
integration too (below). The automations that follow remain useful for
anything else, or to play the adhan your own way.

### Actions at each prayer (3.0, no automation)

On the integration page, **Add prayer action** creates a rule: a
**location**, a **prayer** (Fajr, Shuruq, Dhuhr, Asr, Maghrib, Isha or
Jumu'a), a **moment** and **actions**. The moment is the adhan, the iqamah
(for the five prayers), or **before or after the prayer** with an
**offset** in minutes from the adhan (−15: a quarter of an hour before
Maghrib; 30: Isha + 30 minutes). Actions are written in the editor of
scripts: lights, scenes, scripts, `automation.turn_on`, conditions,
delays… Shuruq has no adhan, but it is the time to open the shutters or to
turn the lights of the dawn off.

Add as many rules as you like, several per prayer if needed; each one is
changed or deleted from its ⋮ menu. The actions start **with the adhan**,
in the background: they never delay it, and an action that fails is
logged without stopping the adhan, the notification or the next actions.
With **Only when the adhan of the prayer is on** (ticked by default), the
**Adhan Fajr** switch of a bedroom also mutes its actions. As for the
events, a prayer that passed while Home Assistant was stopped triggers
nothing at start.

Example: turn the terrace on at Maghrib and off at Isha + 30 minutes, two
rules with these actions:

```yaml
# Maghrib · adhan
- action: light.turn_on
  target:
    entity_id: light.terrace
# Isha, offset 30
- action: light.turn_off
  target:
    entity_id: light.terrace
```

Variables of the templates: `prayer` (`fajr` … `isha`, `shuruq`,
`jumua`), `prayer_name` (translated name), `prayer_label` (icon and name,
such as `🌇 Maghrib`), `kind` (`adhan`, `iqamah`, `offset`), `offset`,
`time` (time of the prayer), `at` (time of the moment: the iqamah, or the
prayer moved by the offset), `location`, `adhan_enabled`, `hijri_date` and
`next_prayer` (`prayer`, `name`, `time`). The number of runs, the last run
and the last error of each rule are in the diagnostics of the integration;
each run shows in the logbook under the name of the rule.

> **Shutters and curtains driven by the sun** (Adaptive Cover Pro and
> similar integrations): a direct `cover.close_cover` is seen there as a
> **manual override**, which suspends the automation for a while. Go
> through the integration of the shutters instead: turn its automatic
> control off then close, press its "apply position" button, or call a
> script of your own that does either:
>
> ```yaml
> # Maghrib · adhan: close without a manual override
> - action: switch.turn_off          # automatic control of the shutters
>   target:
>     entity_id: switch.living_room_shutters_automatic_control
> - action: cover.close_cover
>   target:
>     entity_id: cover.living_room_shutters
> # Fajr: hand back to the automation
> - action: switch.turn_on
>   target:
>     entity_id: switch.living_room_shutters_automatic_control
> ```
>
> Entity names depend on your integration of the shutters.

### Text notification at the adhan (3.0)

The **Notification** section of the location sends a message at the adhan:

- **Notification entities**: one or several `notify` entities (sent with
  `notify.send_message`: Telegram, mobile app, e-mail… when their
  integration creates notify entities);
- **Or an action**: a script of your own, or `telegram_bot.send_message`
  with options; the text is in the variable `message`;
- **When**: the adhan or the iqamah of each prayer. By default, the adhan
  of the five prayers, not Jumu'a (Dhuhr already sounds on Fridays), and
  only when the adhan of the prayer is on;
- **Message at the adhan** (by default
  `🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}`) and
  **message at the iqamah**, with the variables above;
- **Add the Indonesian and Malay names**: `🌌 Fajr (Subuh)`,
  `☀️ Dhuhr (Zuhur)`, `🌙 Isha (Isya)`;
- **Reminder before the adhan** (in minutes, 0: none) and its message;
- **Times of the day at**: a time to send the times of the day in one
  message.

The message goes in the background, without delaying the adhan, and a
sending that fails is tried again (3 attempts, 10 seconds apart).

### Pause the TV during the adhan (3.0)

In the **Adhan** section, **Other players to pause** pauses each of these
players (a TV, another speaker) when it is playing at the adhan. With
**Resume them after the adhan**, they play again when the adhan ends (at
most 7 minutes); otherwise they stay paused, to resume by hand.

### Adhan with the prayer events (simplest)

At each adhan and iqamah the integration fires the event
`muslim_calendar_prayer` (`prayer`, `kind`: `adhan` or `iqamah`, `location`,
`time`) and the event entities **Adhan** and **Iqamah** of the location
change. One automation covers every prayer, Fajr included:

```yaml
alias: "Adhan"
triggers:
  - trigger: state
    entity_id: event.home_adhan
    not_from: unavailable
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.living_room
    data:
      media_content_id: >-
        media-source://media_source/local/{{ 'adhan_fajr.mp3'
        if trigger.to_state.attributes.event_type == 'fajr' else 'adhan.mp3' }}
      media_content_type: music
```

With the bus event, for the iqamah of any location:

```yaml
triggers:
  - trigger: event
    event_type: muslim_calendar_prayer
    event_data:
      kind: iqamah
```

### Fasting reminder the evening before

```yaml
alias: "Sunnah fast tomorrow"
triggers:
  - trigger: time
    at: "21:00:00"
conditions:
  - condition: state
    entity_id: binary_sensor.home_fasting_recommended
    attribute: tomorrow
    state: true
actions:
  - action: notify.notify
    data:
      message: >-
        Fasting recommended tomorrow:
        {{ state_attr('binary_sensor.home_fasting_recommended', 'tomorrow_reasons') | join(', ') }}
```

### A monthly timetable with `get_times`

The action `muslim_calendar.get_times` returns the times of one or more days
(up to 366), for one location (`device_id`) or all of them, with the
iqamahs, imsak, Hijri date and Jumu'a. `muslim_calendar.get_hijri` returns
the Hijri date of a day, its events and whether fasting is recommended.

```yaml
action: muslim_calendar.get_times
data:
  date: "2027-02-01"
  days: 28
response_variable: timetable
```


### Adhan on a speaker at each prayer

```yaml
alias: "Adhan"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_dhuhr
  - trigger: time
    at: sensor.muslim_calendar_asr
  - trigger: time
    at: sensor.muslim_calendar_maghrib
  - trigger: time
    at: sensor.muslim_calendar_isha
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.living_room
    data:
      media_content_id: media-source://media_source/local/adhan.mp3
      media_content_type: music
```

For Fajr, make a second automation with the Fajr adhan (*as-salātu khayrun
min an-nawm*) and a lower volume, for example by adding before playing:

```yaml
  - action: media_player.volume_set
    target:
      entity_id: media_player.bedroom
    data:
      volume_level: 0.25
```

### Turn a light on and pause the TV at the adhan

```yaml
alias: "Adhan: light and TV"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_maghrib
actions:
  - action: light.turn_on
    target:
      entity_id: light.living_room
  - action: media_player.media_pause
    target:
      entity_id: media_player.television
```

### Reminder 15 minutes before the next prayer

```yaml
alias: "Prayer in 15 minutes"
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
```

### Ramadan: waking up for suhur

```yaml
alias: "Suhur"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_imsak
    offset: "-00:45:00"
conditions:
  - condition: state
    entity_id: sensor.muslim_calendar_hijri_month
    state: ramadan
actions:
  - action: light.turn_on
    target:
      entity_id: light.kitchen
```

### Decorations on during the whole of Ramadan

```yaml
alias: "Ramadan lanterns"
triggers:
  - trigger: state
    entity_id: sensor.muslim_calendar_hijri_month
actions:
  - action: >-
      {{ 'switch.turn_on' if trigger.to_state.state == 'ramadan' else 'switch.turn_off' }}
    target:
      entity_id: switch.lanterns
```

### Linking with Halaqa

With the [Halaqa](https://github.com/lunarok/ha-halaqa) integration, start
looped listening of the passage to memorize 20 minutes after Fajr:

```yaml
alias: "Hifz after Fajr"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_fajr
    offset: "00:20:00"
actions:
  - action: halaqa.play
    data:
      device_id: <hifz device>
```

## 7. Assist: ask your questions out loud

Ask Assist, in English, French, Indonesian or Arabic:

- "At what time is Asr?" (also Fajr, imsak, sunrise, Jumu'a…): the next one,
  tomorrow's when today's is past;
- "What is the next prayer?";
- "What is the Hijri date?";
- "When does Ramadan start?" (also Eid al-Fitr, Eid al-Adha, Arafat, Islamic
  New Year, Ashura, Mawlid, Isra and Mi'raj, mid-Sha'ban, Laylat al-Qadr).

With several locations, the answer gives the time of each one.

- **Local agent of Home Assistant**: the option **Assist sentences**
  (on by default, in the options of the integration) writes the file
  `custom_sentences/<language>/muslim_calendar.yaml` in your configuration.
  To adapt the sentences, delete the first line of the file
  (`# Managed by Muslim Calendar`): it will then never be changed again.
- **AI agent** (OpenAI, Anthropic, Google…): nothing to do, the questions
  are tools of the Assist API.

## 8. FAQ

**The times differ from my mosque's.**
Check the calculation method and Asr, then adjust each prayer by a few
minutes in **Adjust the times**.

**The Hijri date is one day off.**
Use the **Hijri date offset** (±1 or ±2 days).

**Ramadan (or Eid) is announced on another day than calculated.**
Set that month only with the action `muslim_calendar.set_month_start`
(Developer tools → Actions): Hijri year and month, and the date of the 1st.
Other months keep the calculation; without a date, back to the calculation.

```yaml
action: muslim_calendar.set_month_start
data:
  hijri_year: 1448
  hijri_month: 9
  date: "2027-02-09"
```

**Asr at my mosque is a few minutes later.**
Some published timetables give Asr 1 to 6 minutes later depending on the
season, while the other prayers match. Add a few minutes to Asr (for example
+3) in **Adjust the times**.

**The times follow a phone but do not move.**
The position is followed live (from a move of about 1 km). Check that the phone's tracker has
coordinates (a zone-only tracker has none).

**The card does not show after an update.**
Clear the cache of the browser (or of the mobile app).

**I travel: the times follow me, but the hours look wrong.**
Since 2.7.2 a location that follows a person or a phone (or custom
coordinates) uses the time zone of where it is, found offline from its
position: its day, its times and the card follow the local clock. Home
Assistant itself still shows timestamp sensors in its own time zone: in
Jakarta, Fajr at 05:30 local time appears at 23:30 (Paris time) on the
entity page. The attribute `local_time` gives `05:30`, with `time_zone`
(`Asia/Jakarta`); the card and Assist use local time.

---

Methods, detailed attributes and development: see the
[README](../../README.md). A problem, an idea?
[Open an issue](https://github.com/lunarok/muslim_calendar/issues).
