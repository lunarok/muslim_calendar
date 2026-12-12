/**
 * Logic of the card, run with `npm test` (node --test, no browser).
 * The time zone is fixed by the script: Europe/Paris.
 */

import assert from "node:assert/strict";
import { test } from "node:test";
import { configForm, EDITOR_FIELDS } from "../src/editor";
import { t } from "../src/i18n";
import {
  DEFAULT_TIMES,
  inZone,
  parseTime,
  pickTimeline,
  setTimeZone,
  zoneLabel,
  currentIndex,
  currentSlot,
  dayFraction,
  deviceEntities,
  eventKey,
  jumuaToday,
  locationName,
  makruhSlots,
  minutesUntil,
  monthRange,
  nextCountdown,
  normalizeConfig,
  parseHijri,
  ramadanActive,
  ramadanDays,
  ramadanRange,
  tableColumns,
} from "../src/logic";
import { cellTime, hijriShort, hijriSpan, printPage } from "../src/month";

test("config of 2.5 keeps its look, with the new sections on", () => {
  const config = normalizeConfig({ type: "custom:muslim-calendar-card", show_qibla: false });
  assert.deepEqual(config.times, DEFAULT_TIMES);
  assert.equal(config.view, "day");
  assert.equal(config.size, "normal");
  assert.equal(config.show_qibla, false);
  assert.equal(config.show_clock, true);
  assert.equal(config.show_iqamah, false);
  assert.equal(config.ramadan_mode, "auto");
  assert.equal(config.events_count, 2);
});

test("config: times in the order of the day, bad values replaced", () => {
  const config = normalizeConfig({
    type: "x",
    times: ["isha", "imsak", "fajr", "bogus" as never],
    size: "huge" as never,
    events_count: 12,
  });
  assert.deepEqual(config.times, ["imsak", "fajr", "isha"]);
  assert.equal(config.size, "normal");
  assert.equal(config.events_count, 5);
  assert.deepEqual(normalizeConfig({ type: "x", times: [] }).times, DEFAULT_TIMES);
});

const hass = {
  states: {},
  entities: {
    "sensor.home_fajr": { entity_id: "sensor.home_fajr", platform: "muslim_calendar", device_id: "home", translation_key: "fajr" },
    "sensor.me_fajr": { entity_id: "sensor.me_fajr", platform: "muslim_calendar", device_id: "me", translation_key: "fajr" },
    "sensor.me_qibla": { entity_id: "sensor.me_qibla", platform: "muslim_calendar", device_id: "me", translation_key: "qibla_direction" },
    "sensor.other": { entity_id: "sensor.other", platform: "other", device_id: "me", translation_key: "fajr" },
  },
  devices: { home: { id: "home", name: "Home" }, me: { id: "me", name: "Me", name_by_user: "Me travelling" } },
};

test("one device per location: the card reads the one chosen", () => {
  assert.deepEqual(deviceEntities(hass, "me"), { fajr: "sensor.me_fajr", qibla_direction: "sensor.me_qibla" });
  assert.deepEqual(deviceEntities(hass), { fajr: "sensor.home_fajr" });
  assert.equal(locationName(hass, "me"), "Me travelling");
  assert.equal(locationName(hass), "Home");
});

test("current period: imsak and tahajjud are never current", () => {
  const at = (h: number, m = 0) => new Date(2026, 11, 14, h, m);
  const times = [
    { key: "imsak", at: at(6, 50) },
    { key: "fajr", at: at(7) },
    { key: "shuruq", at: at(8, 40) },
    { key: "dhuhr", at: at(13, 10) },
  ];
  assert.equal(currentIndex(times, at(6, 55)), -1);
  assert.equal(currentIndex(times, at(7, 1)), 1);
  assert.equal(currentIndex(times, at(14)), 3);
  assert.equal(minutesUntil(at(7), at(6, 58, )), 2);
  assert.equal(minutesUntil(at(7), at(8)), 0);
});

test("makruh slots from the binary sensor, and the one now", () => {
  const slots = makruhSlots({
    current: null,
    tulu_start: "2026-12-14T08:40:00+01:00",
    tulu_end: "2026-12-14T08:55:00+01:00",
    istiwa_start: "2026-12-14T13:05:00+01:00",
    istiwa_end: "2026-12-14T13:10:00+01:00",
    ghurub_start: "2026-12-14T17:00:00+01:00",
    ghurub_end: "2026-12-14T17:15:00+01:00",
  });
  assert.deepEqual(slots.map((s) => s.name), ["tulu", "istiwa", "ghurub"]);
  assert.equal(currentSlot(slots, new Date("2026-12-14T13:07:00+01:00"))?.name, "istiwa");
  assert.equal(currentSlot(slots, new Date("2026-12-14T13:10:00+01:00")), undefined);
  assert.deepEqual(makruhSlots(undefined), []);
});

test("timeline: noon is the middle of the day", () => {
  const day = new Date(2026, 11, 14, 9);
  assert.equal(dayFraction(new Date(2026, 11, 14, 12), day), 0.5);
  assert.equal(dayFraction(new Date(2026, 11, 15, 2), day), 1);
});

test("Ramadan section: auto follows the sensor", () => {
  assert.equal(ramadanActive("auto", "on"), true);
  assert.equal(ramadanActive("auto", "off"), false);
  assert.equal(ramadanActive("on", "off"), true);
  assert.equal(ramadanActive("off", "on"), false);
});

test("countdown: the sooner of iftar and imsak", () => {
  const iftar = "2027-02-20T18:30:00+01:00";
  const imsak = "2027-02-21T06:30:00+01:00";
  assert.equal(nextCountdown(iftar, imsak)?.kind, "iftar");
  assert.equal(nextCountdown("2027-02-21T18:31:00+01:00", imsak)?.kind, "imsak");
  assert.equal(nextCountdown(null, "unknown"), undefined);
});

test("Jumu'a of today from the sensor of the next one", () => {
  const friday = new Date(2026, 11, 18, 11); // Friday 18 December 2026
  const dhuhr = new Date(2026, 11, 18, 13, 3);
  // Before the prayer: the sensor holds today's.
  assert.equal(jumuaToday("2026-12-18T13:30:00+01:00", dhuhr, friday)?.getHours(), 13);
  // After it: next Friday at 13:30, so today was 13:30 too.
  const after = new Date(2026, 11, 18, 15);
  assert.equal(jumuaToday("2026-12-25T13:30:00+01:00", dhuhr, after)?.getMinutes(), 30);
  // No time set at the mosque: next week's Dhuhr, so today's Dhuhr.
  assert.equal(jumuaToday("2026-12-25T13:06:00+01:00", dhuhr, after), dhuhr);
  // Not a Friday.
  assert.equal(jumuaToday("2026-12-18T13:30:00+01:00", dhuhr, new Date(2026, 11, 17, 11)), undefined);
});

test("event key of a sacred night", () => {
  assert.equal(eventKey("Laylat al-Qadr"), "laylat_al_qadr");
  assert.equal(eventKey("Last 10 Nights of Ramadan"), "last_10_nights_of_ramadan");
  assert.notEqual(t("fr", `event.${eventKey("Al-Isra wal-Miraj")}`), `event.al_isra_wal_miraj`);
});

test("month range, across the year", () => {
  const { first, days } = monthRange(new Date(2026, 11, 12), 2);
  assert.equal(first.getFullYear(), 2027);
  assert.equal(first.getMonth(), 1);
  assert.equal(days, 28);
  assert.equal(monthRange(new Date(2028, 0, 31), 1).days, 29);
});

const table = {
  location: "Home <1>",
  method: "france",
  days: [
    { date: "2026-12-17", weekday: "thursday", hijri: "07-07-1448", fajr: "07:10", dhuhr: "13:03", maghrib: "17:05", imsak: "07:00", iqamah: { fajr: "07:30" } },
    { date: "2026-12-18", weekday: "friday", hijri: "08-07-1448", fajr: "07:11", dhuhr: "13:04", jumua: "13:30", maghrib: "17:06", imsak: "07:01" },
  ],
};

test("month table: Hijri labels, Jumu'a column and columns", () => {
  assert.deepEqual(parseHijri("08-07-1448"), { day: 8, month: 7, year: 1448 });
  assert.equal(hijriShort("fr", "08-07-1448"), "8 Rajab");
  assert.equal(hijriSpan("en", table.days), "Rajab 1448 AH");
  assert.equal(hijriSpan("en", [table.days[0], { ...table.days[1], hijri: "01-08-1448" }]), "Rajab – Sha'ban 1448 AH");
  assert.equal(cellTime(table.days[1], "dhuhr", true), "13:30");
  assert.equal(cellTime(table.days[1], "dhuhr", false), "13:04");
  assert.deepEqual(tableColumns(["imsak", "fajr", "tahajjud"]), ["imsak", "fajr"]);
});

test("printed page: escaped, Fridays marked, iqamah when asked", () => {
  const page = printPage("fr", new Date(2026, 11, 1), table, ["imsak", "fajr", "dhuhr", "maghrib"], { iqamah: true, jumua: true });
  assert.match(page, /Home &lt;1&gt;/);
  assert.match(page, /Décembre 2026/);
  assert.match(page, /<tr class="friday">/);
  assert.match(page, /13:30/);
  assert.match(page, /<small>07:30<\/small>/);
  assert.match(page, /dir="ltr"/);
  assert.match(printPage("ar", new Date(2026, 11, 1), table, ["fajr"], { iqamah: false, jumua: false }), /dir="rtl"/);
});

test("editor: every field and option has a label in the main languages", () => {
  for (const lang of ["en", "fr", "id", "ar"]) {
    const form = configForm(lang);
    const labels: string[] = [];
    const walk = (schema: any[]) => {
      for (const item of schema) {
        if (item.schema) walk(item.schema);
        if (item.title) labels.push(item.title);
        if (item.name && !item.type) labels.push(form.computeLabel(item));
        for (const option of item.selector?.select?.options ?? []) labels.push(option.label);
      }
    };
    walk(form.schema);
    assert.ok(labels.length > EDITOR_FIELDS.length);
    for (const label of labels) assert.doesNotMatch(label, /^(section|view|size|ramadan_mode)\.|^show_/, `${lang}: ${label}`);
  }
});

test("Ramadan timetable: from the events sensor, or from today's Hijri day", () => {
  const now = new Date(2026, 11, 12, 10);
  const before = ramadanRange({ hijri_month: 6, hijri_day: 22 }, { event_first_day_of_ramadan: "2027-02-08" }, now)!;
  assert.equal(before.first.getMonth(), 1);
  assert.equal(before.first.getDate(), 7); // the eve, in case of a sighting a day earlier
  assert.equal(before.days, 32);
  const during = ramadanRange({ hijri_month: 9, hijri_day: 3 }, {}, new Date(2027, 1, 10, 10))!;
  assert.equal(during.first.getDate(), 7);
  assert.equal(ramadanRange({ hijri_month: 6 }, {}, now), undefined);
  const days = [{ hijri: "30-08-1448" }, { hijri: "01-09-1448" }, { hijri: "30-09-1448" }, { hijri: "01-10-1448" }];
  assert.deepEqual(ramadanDays(days).map((d) => d.hijri), ["01-09-1448", "30-09-1448"]);
});


test("2.7.2: times of a phone in Jakarta follow the local clock", () => {
  // Asr in Jakarta at 15:10 (UTC+7) is 09:10 in Paris (the browser).
  setTimeZone("Asia/Jakarta");
  const asr = parseTime("2026-12-01T08:10:00+00:00")!;
  assert.equal(asr.getHours(), 15);
  assert.equal(asr.getMinutes(), 10);
  // Late evening in Paris is already tomorrow in Jakarta.
  assert.equal(inZone(new Date("2026-12-01T20:30:00+01:00")).getDate(), 2);
  // The time zone of the browser, none or an unknown one: unchanged.
  for (const tz of ["Europe/Paris", undefined, "Mars/Olympus"]) {
    setTimeZone(tz);
    assert.equal(parseTime("2026-12-01T08:10:00+00:00")!.getHours(), 9);
  }
});

test("2.8: time zone label of a location away from the browser", () => {
  setTimeZone("Asia/Jakarta");
  assert.equal(zoneLabel(new Date("2026-12-01T12:00:00Z")), "Jakarta · UTC+7");
  setTimeZone("America/New_York");
  assert.equal(zoneLabel(new Date("2026-12-01T12:00:00Z")), "New York · UTC-5");
  setTimeZone("Etc/GMT+2");
  assert.equal(zoneLabel(new Date("2026-12-01T12:00:00Z")), "UTC-2");
  setTimeZone("Europe/Paris");
  assert.equal(zoneLabel(new Date("2026-12-01T12:00:00Z")), undefined);
});

test("2.8: a tap on the timeline picks the makruh time or the nearest prayer", () => {
  const items = [
    { from: 0.3, to: 0.32, text: "Tulu" },
    { from: 0.29, text: "Shuruq" },
    { from: 0.53, text: "Dhuhr" },
    { from: 0.62, text: "Asr" },
  ];
  assert.equal(pickTimeline(0.31, items)?.text, "Tulu");
  assert.equal(pickTimeline(0.55, items)?.text, "Dhuhr");
  assert.equal(pickTimeline(0.6, items)?.text, "Asr");
  assert.equal(pickTimeline(0.9, items), undefined);
});
