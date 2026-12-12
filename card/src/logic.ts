/**
 * Pure helpers of the card: no DOM, no Lit, so they run under `node --test`.
 */

export const DOMAIN = "muslim_calendar";

/** Every time the card can show, in the order of the day. */
export const TIME_KEYS = ["imsak", "fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha", "tahajjud"] as const;
export type TimeKey = (typeof TIME_KEYS)[number];
/** Shown when the card has no ``times`` option: the card of 2.5 and before. */
export const DEFAULT_TIMES: TimeKey[] = ["fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha"];
/** Times that can be the "current" one: imsak and tahajjud are moments, not periods. */
export const DAY_TIMES = ["fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha"] as const;
export const PRAYERS = new Set(["fajr", "dhuhr", "asr", "maghrib", "isha"]);

export const SIZES = ["compact", "normal", "large"] as const;
export type Size = (typeof SIZES)[number];
export const VIEWS = ["day", "month", "ramadan"] as const;
export type View = (typeof VIEWS)[number];
export const RAMADAN_MODES = ["auto", "on", "off"] as const;
export type RamadanMode = (typeof RAMADAN_MODES)[number];

export interface HassEntity {
  entity_id: string;
  state: string;
  attributes: Record<string, unknown>;
}

export interface HassEntityEntry {
  entity_id: string;
  device_id?: string | null;
  platform?: string;
  translation_key?: string | null;
}

export interface HassLike {
  states: Record<string, HassEntity>;
  entities?: Record<string, HassEntityEntry>;
  devices?: Record<string, { id: string; name?: string | null; name_by_user?: string | null }>;
}

export interface MuslimCalendarCardConfig {
  type: string;
  /** Device of a location (one per location since 2.5). Default: the first one. */
  device?: string;
  view?: View;
  size?: Size;
  times?: TimeKey[];
  show_iqamah?: boolean;
  show_jumua?: boolean;
  show_location?: boolean;
  show_clock?: boolean;
  show_timeline?: boolean;
  show_makruh?: boolean;
  show_fasting?: boolean;
  show_events?: boolean;
  events_count?: number;
  show_qibla?: boolean;
  ramadan_mode?: RamadanMode;
}

/** The options with their defaults: what the card of 2.5 showed, plus the new sections. */
export type FullConfig = Required<Omit<MuslimCalendarCardConfig, "device">> & { device?: string };

export function normalizeConfig(config: MuslimCalendarCardConfig): FullConfig {
  const pick = <T extends string>(value: unknown, choices: readonly T[], fallback: T): T =>
    choices.includes(value as T) ? (value as T) : fallback;
  const times = Array.isArray(config.times)
    ? TIME_KEYS.filter((key) => config.times!.includes(key))
    : DEFAULT_TIMES;
  const count = Number(config.events_count ?? 2);
  return {
    type: config.type,
    device: config.device || undefined,
    view: pick(config.view, VIEWS, "day"),
    size: pick(config.size, SIZES, "normal"),
    times: times.length ? times : DEFAULT_TIMES,
    show_iqamah: config.show_iqamah === true,
    show_jumua: config.show_jumua !== false,
    show_location: config.show_location === true,
    show_clock: config.show_clock !== false,
    show_timeline: config.show_timeline !== false,
    show_makruh: config.show_makruh !== false,
    show_fasting: config.show_fasting !== false,
    show_events: config.show_events !== false,
    events_count: Number.isFinite(count) ? Math.min(5, Math.max(1, Math.round(count))) : 2,
    show_qibla: config.show_qibla !== false,
    ramadan_mode: pick(config.ramadan_mode, RAMADAN_MODES, "auto"),
  };
}

/** Device of the card: the one configured, or the first Muslim Calendar device. */
export function cardDevice(hass: HassLike, deviceId?: string): string | undefined {
  if (deviceId) return deviceId;
  return Object.values(hass.entities ?? {}).find((e) => e.platform === DOMAIN && e.device_id)?.device_id ?? undefined;
}

/** entity_id of each entity of a device, by translation key. */
export function deviceEntities(hass: HassLike, deviceId?: string): Record<string, string> {
  const result: Record<string, string> = {};
  const device = cardDevice(hass, deviceId);
  for (const entry of Object.values(hass.entities ?? {})) {
    if (entry.platform !== DOMAIN) continue;
    if (device && entry.device_id !== device) continue;
    if (entry.translation_key && !(entry.translation_key in result)) {
      result[entry.translation_key] = entry.entity_id;
    }
  }
  return result;
}

/** Name of the location: the device name, as the user may have renamed it. */
export function locationName(hass: HassLike, deviceId?: string): string {
  const device = cardDevice(hass, deviceId);
  const entry = device ? hass.devices?.[device] : undefined;
  return entry?.name_by_user || entry?.name || "";
}

// Time zone of the location shown (2.7.2): a phone that travels has the
// time zone of where it is. Times are turned into "wall clock" dates of that
// zone, so that hours, days and the timeline follow the local clock.
let zone: string | undefined;
const formatters = new Map<string, Intl.DateTimeFormat>();

/** Use the time zone of the location for the next dates (none: the browser's). */
export function setTimeZone(tz: unknown): void {
  zone = undefined;
  if (typeof tz !== "string" || !tz) return;
  try {
    if (tz !== Intl.DateTimeFormat().resolvedOptions().timeZone) {
      formatter(tz);
      zone = tz;
    }
  } catch {
    // Unknown to this browser: keep its own time zone.
  }
}

function formatter(tz: string): Intl.DateTimeFormat {
  let fmt = formatters.get(tz);
  if (!fmt) {
    fmt = new Intl.DateTimeFormat("en-US", {
      timeZone: tz,
      hourCycle: "h23",
      year: "numeric",
      month: "numeric",
      day: "numeric",
      hour: "numeric",
      minute: "numeric",
      second: "numeric",
    });
    formatters.set(tz, fmt);
  }
  return fmt;
}

/** The date whose local fields are those of ``date`` in the time zone of the location. */
export function inZone(date: Date): Date {
  if (!zone) return date;
  const parts: Record<string, number> = {};
  for (const part of formatter(zone).formatToParts(date)) {
    if (part.type !== "literal") parts[part.type] = Number(part.value);
  }
  return new Date(parts.year, parts.month - 1, parts.day, parts.hour, parts.minute, parts.second, date.getMilliseconds());
}

/**
 * "Jakarta · UTC+7" when the location is in another time zone than the
 * browser (2.8), for the header of the card; undefined otherwise.
 */
export function zoneLabel(date: Date): string | undefined {
  if (!zone) return undefined;
  let offset = "";
  try {
    const part = new Intl.DateTimeFormat("en-US", { timeZone: zone, timeZoneName: "shortOffset" })
      .formatToParts(date)
      .find((p) => p.type === "timeZoneName");
    offset = (part?.value ?? "").replace(/^GMT/, "UTC") || "UTC";
  } catch {
    offset = "";
  }
  const city = zone.startsWith("Etc/") ? "" : (zone.split("/").pop() ?? "").replace(/_/g, " ");
  return [city, offset].filter(Boolean).join(" · ") || undefined;
}

export interface TimelineItem {
  /** Position on the day, 0 to 1. */
  from: number;
  /** End of a span (makruh time); a tick has none. */
  to?: number;
  text: string;
}

/**
 * What a tap on the timeline at ``at`` (0 to 1) points to (2.8): a makruh
 * span under the finger, else the nearest tick within 4 % of the day.
 */
export function pickTimeline(at: number, items: TimelineItem[]): TimelineItem | undefined {
  const span = items.find((item) => item.to !== undefined && at >= item.from && at <= item.to);
  if (span) return span;
  let best: TimelineItem | undefined;
  for (const item of items) {
    if (item.to !== undefined) continue;
    if (Math.abs(item.from - at) <= 0.04 && (!best || Math.abs(item.from - at) < Math.abs(best.from - at))) {
      best = item;
    }
  }
  return best;
}

export function parseTime(state: unknown): Date | undefined {
  if (typeof state !== "string" || !state || state === "unknown" || state === "unavailable") return undefined;
  const date = new Date(state);
  return isNaN(date.getTime()) ? undefined : inZone(date);
}

export function cardinal(degrees: number): string {
  const points = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
  return points[Math.round(degrees / 22.5) % 16];
}

/** Minutes from now to a time, rounded up, never negative. */
export function minutesUntil(at: Date, now: Date): number {
  return Math.max(0, Math.ceil((at.getTime() - now.getTime()) / 60_000));
}

/** Index of the current period among the times of the day: the last one passed. */
export function currentIndex(times: { key: string; at?: Date }[], now: Date): number {
  let current = -1;
  times.forEach(({ key, at }, i) => {
    if (at && at <= now && (DAY_TIMES as readonly string[]).includes(key)) current = i;
  });
  return current;
}

/** Label key of an event from its English name (as the events sensor gives it). */
export function eventKey(name: string): string {
  return name.toLowerCase().replace(/ /g, "_").replace(/'/g, "").replace(/-/g, "_");
}

/** Position of a time on the timeline of a day, from 0 (midnight) to 1. */
export function dayFraction(at: Date, day: Date): number {
  const start = new Date(day.getFullYear(), day.getMonth(), day.getDate()).getTime();
  const fraction = (at.getTime() - start) / 86_400_000;
  return Math.min(1, Math.max(0, fraction));
}

export interface MakruhSlot {
  name: "tulu" | "istiwa" | "ghurub";
  start: Date;
  end: Date;
}

/** The three makruh slots from the attributes of the makruh time binary sensor. */
export function makruhSlots(attributes: Record<string, unknown> | undefined): MakruhSlot[] {
  if (!attributes) return [];
  const slots: MakruhSlot[] = [];
  for (const name of ["tulu", "istiwa", "ghurub"] as const) {
    const start = parseTime(attributes[`${name}_start`]);
    const end = parseTime(attributes[`${name}_end`]);
    if (start && end && end > start) slots.push({ name, start, end });
  }
  return slots;
}

export function currentSlot(slots: MakruhSlot[], now: Date): MakruhSlot | undefined {
  return slots.find((slot) => slot.start <= now && now < slot.end);
}

/** Whether the Ramadan section shows: ``auto`` follows the Ramadan binary sensor. */
export function ramadanActive(mode: RamadanMode, ramadanState: string | undefined): boolean {
  if (mode === "off") return false;
  if (mode === "on") return true;
  return ramadanState === "on";
}

export interface Countdown {
  kind: "iftar" | "imsak";
  at: Date;
}

/** The next of the iftar and the imsak, from the two countdown sensors. */
export function nextCountdown(iftar: unknown, imsak: unknown): Countdown | undefined {
  const candidates: Countdown[] = [];
  const iftarAt = parseTime(iftar);
  const imsakAt = parseTime(imsak);
  if (iftarAt) candidates.push({ kind: "iftar", at: iftarAt });
  if (imsakAt) candidates.push({ kind: "imsak", at: imsakAt });
  candidates.sort((a, b) => a.at.getTime() - b.at.getTime());
  return candidates[0];
}

/** "YYYY-MM-DD" of a local date. */
export function isoDate(day: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${day.getFullYear()}-${pad(day.getMonth() + 1)}-${pad(day.getDate())}`;
}

/** First day and number of days of a Gregorian month, ``shift`` months from ``day``. */
export function monthRange(day: Date, shift = 0): { first: Date; days: number } {
  const first = new Date(day.getFullYear(), day.getMonth() + shift, 1);
  const days = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate();
  return { first, days };
}

/** "dd-mm-yyyy" of get_times to its parts. */
export function parseHijri(value: unknown): { day: number; month: number; year: number } | undefined {
  if (typeof value !== "string") return undefined;
  const match = /^(\d{1,2})-(\d{1,2})-(\d{3,4})$/.exec(value);
  if (!match) return undefined;
  return { day: Number(match[1]), month: Number(match[2]), year: Number(match[3]) };
}

/** One day of the response of the get_times action. */
export interface TableDay {
  date: string;
  weekday: string;
  hijri: string;
  hijri_date?: string;
  imsak?: string;
  fajr?: string;
  shuruq?: string;
  dhuhr?: string;
  asr?: string;
  maghrib?: string;
  isha?: string;
  jumua?: string;
  iqamah?: Record<string, string>;
}

/** Columns of the month table: the times chosen for the card, tahajjud left out (not in get_times). */
export function tableColumns(times: TimeKey[]): Exclude<TimeKey, "tahajjud">[] {
  return times.filter((key): key is Exclude<TimeKey, "tahajjud"> => key !== "tahajjud");
}

/** Escape text for the HTML of the printed page. */
export function escapeHtml(text: string): string {
  return text.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}

function sameDay(a: Date, b: Date): boolean {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
}

/**
 * Time of the Friday prayer of today, or undefined if today is not a Friday.
 *
 * The Jumu'a sensor holds the next one: after the prayer it moves on to the
 * next Friday, at the same local time when a time is set at the mosque, else
 * at Dhuhr. Today's is then a week before, or today's Dhuhr.
 */
export function jumuaToday(sensorState: unknown, dhuhr: Date | undefined, now: Date): Date | undefined {
  if (now.getDay() !== 5) return undefined;
  const next = parseTime(sensorState);
  if (!next) return dhuhr;
  if (sameDay(next, now)) return next;
  const weekBefore = new Date(next);
  weekBefore.setDate(weekBefore.getDate() - 7);
  if (!sameDay(weekBefore, now)) return dhuhr;
  if (dhuhr && Math.abs(weekBefore.getTime() - dhuhr.getTime()) <= 5 * 60_000) return dhuhr;
  return weekBefore;
}

/**
 * Days to ask get_times for the timetable of Ramadan: from the eve of the
 * 1st (the day is the daytime one), for 32 days; the days of Ramadan are then
 * picked by their Hijri month, which includes the corrections of sightings.
 *
 * In Ramadan the start is found from today's Hijri day, else it is the next
 * "First day of Ramadan" of the events sensor.
 */
export function ramadanRange(
  hijri: Record<string, unknown> | undefined,
  events: Record<string, unknown> | undefined,
  now: Date,
): { first: Date; days: number } | undefined {
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  let start: Date | undefined;
  if (Number(hijri?.hijri_month) === 9 && Number(hijri?.hijri_day) > 0) {
    start = new Date(today);
    start.setDate(start.getDate() - (Number(hijri!.hijri_day) - 1));
  } else {
    const value = events?.event_first_day_of_ramadan;
    if (typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value)) start = new Date(`${value}T00:00:00`);
  }
  if (!start || isNaN(start.getTime())) return undefined;
  start.setDate(start.getDate() - 1);
  return { first: start, days: 32 };
}

/** The days of Ramadan among the days of get_times. */
export function ramadanDays<T extends { hijri: string }>(days: T[]): T[] {
  return days.filter((day) => parseHijri(day.hijri)?.month === 9);
}
