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
- [7. FAQ](#7-faq)

---

## 1. Installation

Muslim Calendar needs **Home Assistant 2025.3** or later.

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

Every setting can be changed later with **Configure** on the integration
page; it reloads to apply them. You can add the integration several times,
for example for your home and for a relative in another city.

| Setting | Advice |
|---|---|
| **Location** | home, a person or a phone (times and Qibla follow its position and are recomputed as soon as it moves), or custom coordinates on the map |
| **Calculation method** | take the one of your mosque or of the official body of your country |
| **Asr** | Shafi'i, Maliki, Hanbali (shadow = 1×) or Hanafi (shadow = 2×, later) |
| **High latitudes** | bound for Fajr and Isha when the night is short: middle of the night (default, as in previous versions), seventh of the night or twilight angle. In the polar circles the times of the closest day with a sunrise and a sunset are used |
| **Fajr / Isha angle** | only with the « Custom » method |
| **Language of month and event names** | see [§ 5](#5-language-of-hijri-names) |
| **Adjust the times** | minutes added to or removed from each prayer, to match your mosque's timetable |
| **Hijri date offset** | −2 to +2 days if your country follows the moon sighting |
| **Hijri day starts at** | **Maghrib** (default for new entries): the Hijri date changes at sunset and nights (Laylat al-Qadr, al-Bara'ah, al-Isra', last ten nights) start the evening before. **Midnight**: behaviour before 2.3, kept for existing entries |
| **Imsak** | minutes before Fajr (10 by default; 0, 15 or 20 depending on the mosque) |
| **Iqamah** | minutes between adhan and iqamah (10; 5 for Maghrib and Isha) |
| **Makruh times** | length of the slots after sunrise, before noon and before sunset |

Available methods (angles in the [README](../../README.md#calculation-methods)): `isna`, `moonsighting`, `mwl`, `makkah`, `egypt`, `karachi`, `kuwait`, `qatar`, `dubai`, `singapore`, `jakim`, `kemenag`, `france`, `france_15`, `france_18`, `turkey`, `algeria`, `tunisia`, `morocco`, `russia`, `tehran`, `jafari`, `london`, `custom`.

## 3. The card

Edit a dashboard → **Add card** → **Muslim Calendar**. It shows today's
prayers, the next one with a countdown, the Hijri date, the next events and a
Qibla compass. It follows the language and theme of Home Assistant.

```yaml
type: custom:muslim-calendar-card
device: <device id>   # optional: the first Muslim Calendar device
show_clock: true      # optional
show_events: true     # optional
show_qibla: true      # optional
```

The card finds the device's entities by itself, even when they are renamed.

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

## 7. FAQ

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

---

Methods, detailed attributes and development: see the
[README](../../README.md). A problem, an idea?
[Open an issue](https://github.com/lunarok/muslim_calendar/issues).
