<div dir="rtl">

# Muslim Calendar: دليل الاستخدام

🌐 [Français](../fr/README.md) · [English](../en/README.md) · [Bahasa Indonesia](../id/README.md) · **العربية**

يحسب «Muslim Calendar» داخل Home Assistant **مواقيت الصلاة** و**التاريخ الهجري** و**المناسبات الإسلامية** و**اتجاه القبلة**. كل الحسابات محلية: لا يُستدعى أي خادم على الإنترنت.

- [1. التثبيت](#1-التثبيت)
- [2. الإعدادات](#2-الإعدادات)
- [3. البطاقة](#3-البطاقة)
- [4. المستشعرات](#4-المستشعرات)
- [5. لغة الأسماء الهجرية](#5-لغة-الأسماء-الهجرية)
- [6. الأتمتة: الأذان وغيره](#6-الأتمتة-الأذان-وغيره)
- [7. أسئلة شائعة](#7-أسئلة-شائعة)

---

## 1. التثبيت

يتطلب الإصدار **Home Assistant 2025.3** أو أحدث.

1. افتح **HACS** ← القائمة ⋮ ← **Custom repositories** (المستودعات المخصصة).
2. أضف `https://github.com/lunarok/muslim_calendar` بالنوع **Integration**.
3. ابحث عن **Muslim Calendar** واضغط **Download**، ثم **أعد تشغيل Home Assistant**.
4. **الإعدادات ← الأجهزة والخدمات ← إضافة تكامل ← Muslim Calendar**.

البطاقة مضمّنة في التكامل وتُحمَّل تلقائيًا.

> هل كنت تستعمل **Prayer Horizon Card**؟ احذفها من HACS (ومن موارد Lovelace إن أضفتها يدويًا). لوحات التحكم التي تستعمل `custom:prayer-horizon-card` تبقى صالحة.

## 2. الإعدادات

تُعدَّل كل الإعدادات لاحقًا من زر **تهيئة** في صفحة التكامل، ثم يُعاد تحميله لتطبيقها. يمكنك إضافة التكامل أكثر من مرة، مثلًا للبيت ولقريب في مدينة أخرى.

| الإعداد | نصيحة |
|---|---|
| **الموقع** | البيت أو شخص أو هاتف (تتبع المواقيت والقبلة موقعه وتُعاد حسابها فور تحرّكه)، أو إحداثيات مخصصة على الخريطة |
| **طريقة الحساب** | اختر طريقة مسجدك أو الهيئة الرسمية في بلدك |
| **العصر** | الشافعي والمالكي والحنبلي (الظل = مثله) أو الحنفي (الظل = مثلاه، فيتأخر العصر) |
| **خطوط العرض العليا** | حدّ للفجر والعشاء حين يقصر الليل: منتصف الليل (الافتراضي، كما في الإصدارات السابقة) أو سُبع الليل أو زاوية الشفق. في الدوائر القطبية تُستعمل مواقيت أقرب يوم فيه شروق وغروب |
| **زاويتا الفجر والعشاء** | مع الطريقة «مخصصة» فقط |
| **لغة أسماء الأشهر والمناسبات** | انظر القسم 5 |
| **تعديل المواقيت** | دقائق تُضاف إلى كل صلاة أو تُطرح منها لتوافق جدول مسجدك |
| **إزاحة التاريخ الهجري** | من −2 إلى +2 يوم إن كان بلدك يعتمد رؤية الهلال |
| **بداية اليوم الهجري** | **المغرب** (الافتراضي للإدخالات الجديدة): يتغير التاريخ الهجري عند الغروب، وتبدأ الليالي (ليلة القدر، ليلة البراءة، الإسراء والمعراج، العشر الأواخر) من مساء اليوم السابق. **منتصف الليل**: السلوك السابق للإصدار 2.3، ويبقى للإدخالات الموجودة |
| **الإمساك** | دقائق قبل الفجر (10 افتراضيًا؛ 0 أو 15 أو 20 حسب المسجد) |
| **الإقامة** | الدقائق بين الأذان والإقامة (10؛ و5 للمغرب والعشاء) |
| **أوقات الكراهة** | مدة الأوقات بعد الشروق وقبل الزوال وقبل الغروب |

الطرق المتاحة (الزوايا في [README](../../README.md#calculation-methods)): `isna`, `moonsighting`, `mwl`, `makkah`, `egypt`, `karachi`, `kuwait`, `qatar`, `dubai`, `singapore`, `jakim`, `kemenag`, `france`, `france_15`, `france_18`, `turkey`, `algeria`, `tunisia`, `morocco`, `russia`, `tehran`, `jafari`, `london`, `custom`.

## 3. البطاقة

عدّل لوحة التحكم ← **إضافة بطاقة** ← **Muslim Calendar**. تعرض صلوات اليوم، والصلاة القادمة مع عدّ تنازلي، والتاريخ الهجري، والمناسبات القادمة، وبوصلة القبلة. وتتبع لغة Home Assistant وسمته.

</div>

```yaml
type: custom:muslim-calendar-card
device: <device id>   # اختياري: أول جهاز Muslim Calendar
show_clock: true      # اختياري
show_events: true     # اختياري
show_qibla: true      # اختياري
```
<div dir="rtl">

تجد البطاقة كيانات الجهاز بنفسها، حتى لو غُيّرت أسماؤها.

## 4. المستشعرات

| المستشعر | الحالة | الاستعمال |
|---|---|---|
| الفجر، الشروق، الظهر، العصر، المغرب، العشاء | وقت اليوم | تشغيل الأذان |
| إقامة الفجر… العشاء | وقت الإقامة | تذكير قبل الإقامة |
| الإمساك | قبل الفجر ببضع دقائق (قابل للضبط، 10 افتراضيًا) | السحور في رمضان |
| التهجد | بداية الثلث الأخير من الليل | الاستيقاظ لقيام الليل |
| الصلاة القادمة | `Fajr`… `Isha` | السمات `next_prayer_key` و`next_prayer_name` و`next_prayer_time` و`next_prayer_minutes_until` و`next_prayer_iqamah` |
| وقت الصلاة القادمة | `HH:MM` | العرض |
| إمساك الغد، صلوات الغد | مواقيت الغد | ضبط المنبّه |
| التاريخ الهجري (وللغد) | `21 جمادى الآخرة 1448 هـ` | العرض؛ السمات `hijri_day` و`hijri_month` و`hijri_year` و`hijri_date_arabic`… |
| الشهر الهجري | `ramadan` و`shawwal`… (يُعرض مترجمًا) | أتمتة رمضان |
| الأشهر القادمة | الشهر الهجري القادم | السمة `month_<month>`: تاريخ البداية |
| المناسبات | المناسبة القادمة | السمات `next_event_name` و`next_event_date` و`event_<event>`؛ ومنذ 2.3 `next_event_start` و`next_event_end` (تبدأ الليلة عند مغرب اليوم السابق) و`next_event_night` |
| وقت الكراهة (مستشعر ثنائي) | يعمل أثناء وقت الكراهة | السمة `current`: `tulu` أو `istiwa` أو `ghurub` |
| اتجاه القبلة | بالدرجات من الشمال | |
| المناسبات الإسلامية (تقويم) | المناسبات وبدايات الأشهر | تقويم Home Assistant |

المواقيت طوابع زمنية حقيقية: استعملها مباشرة في مُشغِّل «الوقت» (`at: sensor.…_fajr`) مع إزاحة عند الحاجة.

## 5. لغة الأسماء الهجرية

يحدد إعداد **لغة أسماء الأشهر والمناسبات** لغة **حالة** مستشعرات التاريخ الهجري والأشهر القادمة والمناسبات والتقويم: العربية أو الإنجليزية أو الفرنسية أو الإندونيسية (الافتراضي: لغة Home Assistant).

تبقى **السمات** بالإنجليزية كي لا تتأثر الأتمتة باللغة، وتوجد الأسماء العربية دائمًا في `hijri_date_arabic` و`hijri_month_arabic` و`next_event_arabic`.

> في الأتمتة اختبر مستشعر **الشهر الهجري** (`ramadan`) أو السمات، لا الحالة المترجمة للتاريخ.

## 6. الأتمتة: الأذان وغيره

استبدل `muslim_calendar` باسم جهازك في المعرّفات (الإعدادات ← الكيانات). لملف صوتي، ارفعه في **الوسائط ← الوسائط المحلية** (مجلد `media/` في Home Assistant).

### الأذان على مكبّر صوت عند كل صلاة

</div>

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
<div dir="rtl">

للفجر أنشئ أتمتة ثانية بأذان الفجر («الصلاة خير من النوم») وبصوت أخفض، مثلًا بإضافة هذا قبل التشغيل:

</div>

```yaml
  - action: media_player.volume_set
    target:
      entity_id: media_player.bedroom
    data:
      volume_level: 0.25
```
<div dir="rtl">

### تذكير قبل الصلاة القادمة بربع ساعة

</div>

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
        {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_name') }}:
        {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_minutes_until') }} min
```
<div dir="rtl">

### رمضان: الاستيقاظ للسحور

</div>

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
<div dir="rtl">

### الربط مع «حلقة»

مع تكامل [Halaqa](https://github.com/lunarok/ha-halaqa)، شغّل الاستماع المكرّر لمقطع الحفظ بعد الفجر بعشرين دقيقة:

</div>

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
<div dir="rtl">

## 7. أسئلة شائعة

**المواقيت تختلف عن مواقيت مسجدي.**
تحقق من طريقة الحساب ومذهب العصر، ثم عدّل كل صلاة ببضع دقائق في **تعديل المواقيت**.

**التاريخ الهجري يختلف بيوم.**
استعمل **إزاحة التاريخ الهجري** (±1 أو ±2 يوم).

**أُعلن رمضان (أو العيد) في يوم غير المحسوب.**
حدّد ذلك الشهر وحده بالإجراء `muslim_calendar.set_month_start` (أدوات المطور ← الإجراءات): السنة والشهر الهجريان وتاريخ أول الشهر. تبقى الأشهر الأخرى على الحساب؛ ومن دون تاريخ يُرجع إلى الحساب.

```yaml
action: muslim_calendar.set_month_start
data:
  hijri_year: 1448
  hijri_month: 9
  date: "2027-02-09"
```

**العصر في مسجدي متأخر ببضع دقائق.**
بعض الجداول المنشورة تجعل العصر متأخرًا من دقيقة إلى ست دقائق حسب الفصل، بينما تتطابق الصلوات الأخرى. أضف بضع دقائق إلى العصر (مثل +3) في **تعديل المواقيت**.

**المواقيت تتبع هاتفًا لكنها لا تتغير.**
يُتابَع الموقع مباشرة (ابتداءً من انتقال نحو 1 كم). تأكد أن متتبّع الهاتف يملك إحداثيات (المتتبّع القائم على المناطق فقط لا يملكها).

**البطاقة لا تظهر بعد التحديث.**
امسح ذاكرة المتصفح المؤقتة (أو ذاكرة تطبيق الهاتف).

---

الطرق والسمات المفصّلة والتطوير: انظر [README](../../README.md). مشكلة أو فكرة؟ [افتح بلاغًا](https://github.com/lunarok/muslim_calendar/issues).

</div>
