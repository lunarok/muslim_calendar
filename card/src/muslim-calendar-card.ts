/**
 * Muslim Calendar card: prayer times of the day, next prayer, Hijri date,
 * timeline with the makruh times, Ramadan and fasting, next Islamic events,
 * Qibla compass, and a printable timetable of the month.
 *
 * Shipped with the muslim_calendar integration and loaded automatically.
 * It reads the entities of one location (one device per location since 2.5)
 * by their translation key, so renamed entities keep working. Formerly the
 * Prayer Horizon Card (custom:prayer-horizon-card), a name still accepted.
 */

import { LitElement, css, html, nothing, svg, type PropertyValues } from "lit";
import { configForm } from "./editor";
import { isRtl, t } from "./i18n";
import {
  type FullConfig,
  type HassEntity,
  type HassLike,
  type MuslimCalendarCardConfig,
  PRAYERS,
  type View,
  cardDevice,
  cardinal,
  currentIndex,
  currentSlot,
  dayFraction,
  deviceEntities,
  eventKey,
  isoDate,
  jumuaToday,
  locationName,
  makruhSlots,
  minutesUntil,
  monthRange,
  nextCountdown,
  normalizeConfig,
  ramadanDays,
  ramadanRange,
  parseHijri,
  inZone,
  parseTime,
  pickTimeline,
  ramadanActive,
  setTimeZone,
  type TimelineItem,
  zoneLabel,
  tableColumns,
} from "./logic";
import { type MonthTable, cellTime, fetchMonth, hijriShort, hijriSpan, monthTitle, printHtml, printPage } from "./month";

export type { MuslimCalendarCardConfig } from "./logic";
export { deviceEntities } from "./logic";

interface HomeAssistant extends HassLike {
  locale?: { language?: string; time_format?: string };
  language?: string;
  callWS<T>(message: Record<string, unknown>): Promise<T>;
}

export class MuslimCalendarCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _view: { state: true },
    _shift: { state: true },
    _table: { state: true },
    _tableError: { state: true },
    _picked: { state: true },
  };

  hass?: HomeAssistant;
  private _config?: FullConfig;
  /** View shown: the one of the config, until the user switches. */
  private _view: View = "day";
  /** Month shown, in months from the current one. */
  private _shift = 0;
  private _table?: MonthTable & { key: string };
  private _tableError?: string;
  /** What the last tap on the timeline points to (2.8). */
  private _picked?: TimelineItem;
  private _loading?: string;
  /** Month whose loading failed: not asked again at each update. */
  private _errorKey?: string;
  private _timer?: number;

  setConfig(config: MuslimCalendarCardConfig): void {
    if (!config) throw new Error("Invalid configuration");
    this._config = normalizeConfig(config);
    this._view = this._config.view;
  }

  getCardSize(): number {
    if (this._view !== "day") return 12;
    return this._config?.size === "compact" ? 2 : this._config?.size === "large" ? 8 : 6;
  }

  getGridOptions() {
    const size = this._config?.size;
    return {
      columns: size === "compact" ? 6 : 12,
      min_columns: size === "compact" ? 3 : 6,
      rows: "auto",
    };
  }

  static getStubConfig(): Partial<MuslimCalendarCardConfig> {
    return {};
  }

  static getConfigForm() {
    return configForm(currentLanguage());
  }

  connectedCallback(): void {
    super.connectedCallback();
    // Redraw twice a minute: current prayer, countdowns, timeline and clock.
    this._timer = window.setInterval(() => this.requestUpdate(), 30_000);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    window.clearInterval(this._timer);
  }

  protected shouldUpdate(changed: PropertyValues): boolean {
    if (!changed.has("hass") || changed.size > 1) return true;
    const old = changed.get("hass") as HomeAssistant | undefined;
    if (!old || !this.hass) return true;
    const ids = Object.values(deviceEntities(this.hass, this._config?.device));
    return ids.some((id) => old.states[id] !== this.hass!.states[id]);
  }

  protected updated(): void {
    if (this._view !== "day") this._loadMonth();
  }

  private get _lang(): string | undefined {
    return this.hass?.locale?.language ?? this.hass?.language;
  }

  private _t(key: string, vars?: Record<string, string>): string {
    return t(this._lang, key, vars);
  }

  private _time(date: Date | undefined): string {
    if (!date) return "--:--";
    const h12 = this.hass?.locale?.time_format === "12";
    return date.toLocaleTimeString(this._lang, { hour: "2-digit", minute: "2-digit", hour12: h12 });
  }

  private _duration(minutes: number): string {
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return h ? this._t("hours", { h: String(h), m: String(m).padStart(2, "0") }) : this._t("minutes", { m: String(m) });
  }

  protected render() {
    if (!this._config || !this.hass) return nothing;
    const config = this._config;
    const ids = deviceEntities(this.hass, config.device);
    if (!Object.keys(ids).length) {
      return html`<ha-card><div class="empty">${this._t("not_found")}</div></ha-card>`;
    }
    const state = (key: string): HassEntity | undefined => (ids[key] ? this.hass!.states[ids[key]] : undefined);
    // Times in the time zone of the location (2.7.2).
    setTimeZone(state("next_prayer")?.attributes.time_zone);
    return html`
      <ha-card class="size-${config.size}" dir=${isRtl(this._lang) ? "rtl" : "ltr"}>
        <div class="card">
          ${this._view === "day" ? this._renderDay(config, state, inZone(new Date())) : this._renderMonth(config, state)}
        </div>
      </ha-card>
    `;
  }

  // ---------------------------------------------------------------- day view

  private _renderDay(config: FullConfig, state: (key: string) => HassEntity | undefined, now: Date) {
    const compact = config.size === "compact";
    const dhuhr = parseTime(state("dhuhr")?.state);
    const jumua = config.show_jumua ? jumuaToday(state("jumua")?.state, dhuhr, now) : undefined;
    const times = config.times.map((key) => ({
      key,
      label: key === "dhuhr" && jumua ? "jumua" : key,
      at: key === "dhuhr" && jumua ? jumua : parseTime(state(key)?.state),
      iqamah: PRAYERS.has(key) ? parseTime(state(`iqamah_${key}`)?.state) : undefined,
    }));
    const current = currentIndex(times, now);
    const next = state("next_prayer");
    const nextKey = (next?.attributes.next_prayer_key as string) ?? "";
    const nextAt = parseTime(next?.attributes.next_prayer_timestamp);
    const ramadan = ramadanActive(config.ramadan_mode, state("ramadan")?.state);
    const slots = makruhSlots(state("makruh_time")?.attributes);
    const slot = config.show_makruh ? currentSlot(slots, now) : undefined;

    return html`
      ${this._renderHeader(config, compact ? state("hijri_date") : undefined)}
      ${ramadan ? this._renderRamadan(state, now, compact) : nothing}
      <div class="prayers" style="--count: ${times.length}">
        ${times.map(
          ({ key, label, at, iqamah }, i) => html`
            <div class="prayer ${i === current ? "current" : ""} ${key === nextKey && PRAYERS.has(key) ? "next" : ""}">
              <span class="label">${this._t(label)}</span>
              <span class="time">${this._time(at)}</span>
              ${config.show_iqamah && iqamah && !compact
                ? html`<span class="iqamah">${this._t("iqamah_short")} ${this._time(iqamah)}</span>`
                : nothing}
            </div>
          `,
        )}
      </div>
      ${nextAt ? this._renderNext(nextKey, nextAt, now) : nothing}
      ${slot ? html`<div class="makruh-now">${this._t("makruh_now", { name: this._t(`makruh.${slot.name}`), time: this._time(slot.end) })}</div>` : nothing}
      ${compact
        ? nothing
        : html`
            ${config.show_timeline ? this._renderTimeline(times, config.show_makruh ? slots : [], now) : nothing}
            ${config.show_fasting && !ramadan ? this._renderFasting(state, now) : nothing}
            ${this._renderInfo(state("hijri_date"), now, config.show_qibla ? state("qibla_direction") : undefined)}
            ${config.show_events ? this._renderEvents(state("events"), now, config.events_count) : nothing}
          `}
    `;
  }

  private _renderHeader(config: FullConfig, hijri: HassEntity | undefined) {
    const name = config.show_location ? locationName(this.hass!, config.device) : "";
    const hijriText = hijri ? this._hijriText(hijri) : "";
    // Away from the time zone of the browser: where, and its offset (2.8).
    const zone = zoneLabel(new Date());
    if (!name && !hijriText && !zone) return nothing;
    return html`
      <div class="header">
        <span class="location">
          ${name}
          ${zone ? html`<span class="zone small"><ha-icon icon="mdi:earth"></ha-icon>${zone}</span>` : nothing}
        </span>
        ${hijriText ? html`<span class="hijri small">${hijriText}</span>` : nothing}
      </div>
    `;
  }

  private _renderNext(key: string, at: Date, now: Date) {
    const time = this._duration(minutesUntil(at, now));
    return html`<div class="next-line">${this._t("next_prayer", { prayer: this._t(key), time })}</div>`;
  }

  /** 24 hours, the prayers as ticks, the makruh times hatched, and now. */
  private _renderTimeline(times: { key: string; label: string; at?: Date }[], slots: ReturnType<typeof makruhSlots>, now: Date) {
    const pct = (at: Date) => `${(dayFraction(at, now) * 100).toFixed(2)}%`;
    const start = this._isRtl ? "right" : "left";
    // A tap shows the time of the nearest prayer or the makruh time under
    // the finger: there is no hover on a phone (2.8).
    const items: TimelineItem[] = [
      ...slots.map((slot) => ({
        from: dayFraction(slot.start, now),
        to: dayFraction(slot.end, now),
        text: `${this._t(`makruh.${slot.name}`)} ${this._time(slot.start)}–${this._time(slot.end)}`,
      })),
      ...times
        .filter(({ at }) => at && at.getDate() === now.getDate())
        .map(({ label, at }) => ({ from: dayFraction(at!, now), text: `${this._t(label)} ${this._time(at)}` })),
    ];
    const onTap = (ev: MouseEvent) => {
      const rect = (ev.currentTarget as HTMLElement).getBoundingClientRect();
      if (!rect.width) return;
      let at = (ev.clientX - rect.left) / rect.width;
      if (this._isRtl) at = 1 - at;
      this._picked = pickTimeline(at, items);
    };
    const picked = this._picked && items.find((item) => item.text === this._picked!.text);
    const pickedAt = picked ? (picked.to !== undefined ? (picked.from + picked.to) / 2 : picked.from) : 0;
    const align = pickedAt < 0.12 ? "start" : pickedAt > 0.88 ? "end" : "middle";
    return html`
      <div class="timeline" role="img" aria-label=${this._t("timeline")}>
        ${picked
          ? html`<div class="pick-row"><span class="pick pick-${align}" style="${start}: ${(pickedAt * 100).toFixed(2)}%">${picked.text}</span></div>`
          : nothing}
        <div class="track" @click=${onTap}>
          ${slots.map((slot) => {
            const left = dayFraction(slot.start, now) * 100;
            const width = Math.max(0.6, dayFraction(slot.end, now) * 100 - left);
            return html`<div
              class="makruh"
              style="${start}: ${left.toFixed(2)}%; width: ${width.toFixed(2)}%"
              title="${this._t(`makruh.${slot.name}`)} ${this._time(slot.start)}–${this._time(slot.end)}"
            ></div>`;
          })}
          ${times.map(({ key, label, at }) =>
            at && at.getDate() === now.getDate()
              ? html`<div
                  class="tick ${PRAYERS.has(key) ? "prayer-tick" : ""}"
                  style="${start}: ${pct(at)}"
                  title="${this._t(label)} ${this._time(at)}"
                ></div>`
              : nothing,
          )}
          <div class="now" style="${start}: ${pct(now)}"></div>
        </div>
        <div class="tick-labels" aria-hidden="true">
          ${[0, 6, 12, 18, 24].map((hour) => html`<span style="${start}: ${(hour / 24) * 100}%">${String(hour).padStart(2, "0")}</span>`)}
        </div>
        ${slots.length ? html`<div class="legend"><span class="swatch"></span>${this._t("makruh_legend")}</div>` : nothing}
      </div>
    `;
  }

  private get _isRtl(): boolean {
    return isRtl(this._lang);
  }

  private _renderRamadan(state: (key: string) => HassEntity | undefined, now: Date, compact: boolean) {
    const ramadan = state("ramadan");
    const day = ramadan?.attributes.day as number | null | undefined;
    const iftar = state("iftar");
    const suhur = state("suhur");
    const countdown = nextCountdown(iftar?.attributes.time, suhur?.attributes.time);
    const night = state("sacred_night");
    const nightName = night?.state === "on" ? (night.attributes.name as string | undefined) : undefined;
    const imsakAt = parseTime(suhur?.attributes.time);
    const iftarAt = parseTime(iftar?.attributes.time);
    return html`
      <div class="ramadan">
        <div class="ramadan-title">
          <ha-icon icon="mdi:star-crescent"></ha-icon>
          <span>
            ${ramadan?.state === "on"
              ? day
                ? this._t("ramadan_day", { day: String(day) })
                : this._t("month.9")
              : this._t("suhur_iftar")}
          </span>
          ${nightName ? html`<span class="night">${this._t(`event.${eventKey(nightName)}`)}</span>` : nothing}
          ${compact
            ? nothing
            : html`<button class="icon-button" title=${this._t("show_ramadan")} @click=${() => this._setView("ramadan")}>
                <ha-icon icon="mdi:table-clock"></ha-icon>
              </button>`}
        </div>
        ${countdown
          ? html`<div class="countdown">
              ${this._t(countdown.kind === "iftar" ? "iftar_in" : "imsak_in", {
                time: this._duration(minutesUntil(countdown.at, now)),
              })}
            </div>`
          : nothing}
        ${compact
          ? nothing
          : html`<div class="ramadan-times">
              <span>${this._t("imsak")} ${this._time(imsakAt)}</span>
              <span>${this._t("iftar")} ${this._time(iftarAt)}</span>
            </div>`}
      </div>
    `;
  }

  /** Outside Ramadan: a Sunnah fast today or tomorrow, or a day when fasting is forbidden. */
  private _renderFasting(state: (key: string) => HassEntity | undefined, now: Date) {
    const recommended = state("fasting_recommended");
    const forbidden = state("fasting_forbidden");
    const iftar = state("iftar");
    const lines = [];
    const reasons = (list: unknown) =>
      (Array.isArray(list) ? list : []).map((reason) => this._t(`fast.${reason}`)).join(", ");
    if (forbidden?.state === "on") {
      const kind = forbidden.attributes.kind === "haram" ? "fast_forbidden" : "fast_disliked";
      lines.push(html`<div class="fast ${kind}">${this._t(kind, { reason: this._t(`fast.${forbidden.attributes.reason}`) })}</div>`);
    } else if (recommended?.state === "on") {
      const iftarAt = parseTime(iftar?.attributes.time);
      lines.push(
        html`<div class="fast recommended">
          ${this._t("fast_recommended", { reason: reasons(recommended.attributes.reasons) })}
          ${iftarAt && iftar?.attributes.date === isoDate(now)
            ? html`<span class="muted">· ${this._t("iftar_in", { time: this._duration(minutesUntil(iftarAt, now)) })}</span>`
            : nothing}
        </div>`,
      );
    }
    if (recommended?.attributes.tomorrow === true) {
      const imsak = parseTime(state("tomorrow_imsak")?.state);
      lines.push(
        html`<div class="fast tomorrow">
          ${this._t("fast_tomorrow", { reason: reasons(recommended.attributes.tomorrow_reasons) })}
          ${imsak ? html`<span class="muted">· ${this._t("imsak")} ${this._time(imsak)}</span>` : nothing}
        </div>`,
      );
    }
    return lines.length ? html`<div class="fasting">${lines}</div>` : nothing;
  }

  private _dateShort(iso: string): string {
    return new Date(`${iso}T12:00:00`).toLocaleDateString(this._lang, { day: "numeric", month: "short", year: "numeric" });
  }

  private _hijriText(hijri: HassEntity): string {
    const day = hijri.attributes.hijri_day;
    const month = hijri.attributes.hijri_month;
    const year = hijri.attributes.hijri_year;
    if (day && month && year) return `${day} ${this._t(`month.${month}`)} ${year} ${this._t("ah")}`;
    return hijri.state ?? "";
  }

  /** Hijri date, Qibla (2.8: in the same row) and clock. */
  private _renderInfo(hijri: HassEntity | undefined, now: Date, qibla?: HassEntity) {
    const text = hijri ? this._hijriText(hijri) : "";
    return html`
      <div class="info">
        <div>
          <span class="section">${this._t("hijri_date")}</span>
          <span class="hijri">${text || "—"}</span>
        </div>
        ${qibla ? this._renderQibla(qibla) : html`<span></span>`}
        <div class="info-end">
          ${this._config?.show_clock ? html`<span class="clock">${this._time(now)}</span>` : nothing}
          <button class="icon-button" title=${this._t("show_month")} @click=${() => this._setView("month")}>
            <ha-icon icon="mdi:calendar-month-outline"></ha-icon>
          </button>
        </div>
      </div>
    `;
  }

  private _renderEvents(events: HassEntity | undefined, now: Date, count: number) {
    if (!events) return nothing;
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const upcoming = Object.entries(events.attributes)
      .filter(([name, value]) => name.startsWith("event_") && typeof value === "string" && value)
      // event_eid_al-adha -> eid_al_adha: label keys use underscores only
      .map(([name, value]) => ({ key: name.slice(6).replace(/-/g, "_"), date: new Date(`${value}T00:00:00`) }))
      .filter((ev) => !isNaN(ev.date.getTime()) && ev.date >= today)
      .sort((a, b) => a.date.getTime() - b.date.getTime())
      .slice(0, count);
    if (!upcoming.length) return nothing;
    const tomorrow = new Date(today.getTime() + 86_400_000);
    const when = (date: Date) =>
      date.getTime() === today.getTime()
        ? this._t("today")
        : date.getTime() === tomorrow.getTime()
          ? this._t("tomorrow")
          : date.toLocaleDateString(this._lang, { day: "numeric", month: "short", year: "numeric" });
    return html`
      <div class="events">
        <span class="section">${this._t("next_events")}</span>
        <div class="event-list">
          ${upcoming.map(
            (ev) => html`
              <div class="event">
                <span class="event-name">${this._t(`event.${ev.key}`)}</span>
                <span class="event-date">${when(ev.date)}</span>
              </div>
            `,
          )}
        </div>
      </div>
    `;
  }

  private _renderQibla(qibla: HassEntity | undefined) {
    const degrees = parseFloat(qibla?.state ?? "");
    if (isNaN(degrees)) return nothing;
    const rad = ((degrees - 90) * Math.PI) / 180;
    const x = Math.cos(rad) * 26;
    const y = Math.sin(rad) * 26;
    return html`
      <div class="qibla">
        <svg viewBox="-35 -35 70 70" class="compass" aria-hidden="true">
          <circle r="33" fill="none" stroke="var(--divider-color)" stroke-width="1.5" />
          ${[
            ["N", 0, -25],
            ["E", 25, 0],
            ["S", 0, 25],
            ["W", -25, 0],
          ].map(
            ([label, lx, ly]) =>
              svg`<text x=${lx} y=${ly} text-anchor="middle" dominant-baseline="central" class="point">${label}</text>`,
          )}
          <line x1="0" y1="0" x2=${x} y2=${y} class="needle" />
          <circle cx=${x} cy=${y} r="4" class="needle-head" />
          <circle r="3" class="needle-head" />
        </svg>
        <div class="qibla-text">
          <span class="section">${this._t("qibla")}</span>
          <span class="degrees">${degrees.toFixed(1)}°</span>
          <span class="cardinal">${cardinal(degrees)}</span>
        </div>
      </div>
    `;
  }

  // -------------------------------------------------------------- month view

  private _setView(view: View): void {
    this._view = view;
    this._shift = 0;
    this._errorKey = undefined;
    this._tableError = undefined;
  }

  /** Days of the timetable shown: a Gregorian month, or the month of Ramadan. */
  private _range(state?: (key: string) => HassEntity | undefined) {
    const device = cardDevice(this.hass!, this._config?.device);
    if (this._view === "ramadan") {
      const ids = deviceEntities(this.hass!, this._config?.device);
      const get = state ?? ((key: string) => (ids[key] ? this.hass!.states[ids[key]] : undefined));
      const range = ramadanRange(get("hijri_date")?.attributes, get("events")?.attributes, inZone(new Date()));
      if (!range) return undefined;
      return { key: `${device ?? ""}/ramadan/${isoDate(range.first)}`, ...range, device };
    }
    const { first, days } = monthRange(inZone(new Date()), this._shift);
    return { key: `${device ?? ""}/${isoDate(first)}`, first, days, device };
  }

  private async _loadMonth(): Promise<void> {
    if (!this.hass) return;
    const range = this._range();
    if (!range) return;
    const { key, first, days, device } = range;
    if (this._table?.key === key || this._loading === key || this._errorKey === key) return;
    this._loading = key;
    this._tableError = undefined;
    try {
      const table = await fetchMonth(this.hass, device, isoDate(first), days);
      if (this._view === "ramadan") table.days = ramadanDays(table.days);
      if (this._loading === key) this._table = { ...table, key };
    } catch (err) {
      if (this._loading === key) {
        this._errorKey = key;
        this._tableError = (err as { message?: string })?.message ?? String(err);
      }
    } finally {
      if (this._loading === key) this._loading = undefined;
    }
  }

  private _renderMonth(config: FullConfig, state: (key: string) => HassEntity | undefined) {
    const range = this._range(state);
    const ramadan = this._view === "ramadan";
    const table = range && this._table?.key === range.key ? this._table : undefined;
    const columns = tableColumns(config.times);
    const today = isoDate(inZone(new Date()));
    const title = ramadan
      ? `${this._t("month.9")} ${table ? (parseHijri(table.days[0]?.hijri)?.year ?? "") : ""}`.trim()
      : monthTitle(this._lang, range!.first);
    const sub = ramadan
      ? table?.days.length
        ? `${this._dateShort(table.days[0].date)} – ${this._dateShort(table.days[table.days.length - 1].date)}`
        : ""
      : table
        ? hijriSpan(this._lang, table.days)
        : "";
    const print = () =>
      table &&
      range &&
      printHtml(
        printPage(this._lang, range.first, table, config.times, {
          iqamah: config.show_iqamah,
          jumua: config.show_jumua,
          title: ramadan ? title : undefined,
          subtitle: ramadan ? sub : undefined,
        }),
      );
    return html`
      <div class="month-header">
        ${ramadan
          ? nothing
          : html`<button class="icon-button" title=${this._t("previous_month")} @click=${() => (this._shift -= 1)}>
              <ha-icon icon=${this._isRtl ? "mdi:chevron-right" : "mdi:chevron-left"}></ha-icon>
            </button>`}
        <div class="month-title">
          <span class="title">${title}</span>
          <span class="sub">${[config.show_location ? table?.location : "", sub].filter(Boolean).join(" · ")}</span>
        </div>
        ${ramadan
          ? nothing
          : html`<button class="icon-button" title=${this._t("next_month")} @click=${() => (this._shift += 1)}>
              <ha-icon icon=${this._isRtl ? "mdi:chevron-left" : "mdi:chevron-right"}></ha-icon>
            </button>`}
        <button class="icon-button" title=${this._t("print")} ?disabled=${!table} @click=${print}>
          <ha-icon icon="mdi:printer-outline"></ha-icon>
        </button>
        <button
          class="icon-button"
          title=${this._t(ramadan ? "show_month" : "show_ramadan")}
          @click=${() => this._setView(ramadan ? "month" : "ramadan")}
        >
          <ha-icon icon=${ramadan ? "mdi:calendar-month-outline" : "mdi:star-crescent"}></ha-icon>
        </button>
        <button class="icon-button" title=${this._t("show_day")} @click=${() => this._setView("day")}>
          <ha-icon icon="mdi:view-day-outline"></ha-icon>
        </button>
      </div>
      ${!range
        ? html`<div class="empty">${this._t("ramadan_unknown")}</div>`
        : this._tableError
        ? html`<div class="empty">${this._t("month_error")} (${this._tableError})</div>`
        : !table
          ? html`<div class="empty">${this._t("loading")}</div>`
          : html`
              <div class="table-wrap">
                <table class="month">
                  <thead>
                    <tr>
                      <th></th>
                      <th class="hijri-col">${this._t(ramadan ? "month.9" : "hijri_short")}</th>
                      ${columns.map((key) => html`<th>${this._t(key)}</th>`)}
                    </tr>
                  </thead>
                  <tbody>
                    ${table.days.map((day, index) => {
                      const date = new Date(`${day.date}T12:00:00`);
                      return html`
                        <tr class="${day.weekday === "friday" ? "friday" : ""} ${day.date === today ? "today" : ""}">
                          <th>
                            ${date.getDate()}
                            <span class="wd">${date.toLocaleDateString(this._lang, { weekday: "short" })}</span>
                          </th>
                          <td class="hijri-col">${ramadan ? index + 1 : hijriShort(this._lang, day.hijri)}</td>
                          ${columns.map(
                            (key) => html`<td>
                              ${cellTime(day, key, config.show_jumua)}
                              ${config.show_iqamah && day.iqamah?.[key] ? html`<small>${day.iqamah[key]}</small>` : nothing}
                            </td>`,
                          )}
                        </tr>
                      `;
                    })}
                  </tbody>
                </table>
              </div>
              ${config.show_jumua ? html`<div class="note">${this._t("print_jumua_note")}</div>` : nothing}
            `}
    `;
  }

  static styles = css`
    :host {
      display: block;
    }
    .card {
      padding: 12px;
      container-type: inline-size;
    }
    .empty {
      padding: 16px;
      color: var(--secondary-text-color);
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      padding: 0 4px 8px;
    }
    .location {
      font-weight: 600;
      font-size: 1.05em;
    }
    .small {
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .prayers {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 4px;
    }
    @container (min-width: 520px) {
      .prayers {
        grid-template-columns: repeat(var(--count), 1fr);
      }
    }
    .size-compact .prayers {
      grid-template-columns: repeat(var(--count), 1fr);
      gap: 2px;
    }
    .prayer {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 8px 4px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: var(--secondary-background-color);
      border: 2px solid transparent;
      min-width: 0;
    }
    .size-compact .prayer {
      padding: 4px 2px;
      border-radius: 8px;
    }
    .prayer.next {
      border-color: var(--primary-color);
    }
    .prayer.current {
      background: var(--primary-color);
    }
    .label {
      font-size: 0.75em;
      font-weight: 500;
      color: var(--secondary-text-color);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 100%;
    }
    .size-compact .label {
      font-size: 0.65em;
      letter-spacing: 0;
    }
    .time {
      font-size: 1.1em;
      font-weight: 600;
      margin-top: 2px;
      color: var(--primary-text-color);
      font-variant-numeric: tabular-nums;
    }
    .size-compact .time {
      font-size: 0.95em;
    }
    .size-large .time {
      font-size: 1.8em;
    }
    .size-large .label {
      font-size: 0.95em;
    }
    .size-large .prayer {
      padding: 14px 6px;
    }
    .iqamah {
      font-size: 0.7em;
      color: var(--secondary-text-color);
    }
    .prayer.current .label,
    .prayer.current .time,
    .prayer.current .iqamah {
      color: var(--text-primary-color, #fff);
    }
    .next-line,
    .makruh-now {
      text-align: center;
      padding: 8px 0 0;
      color: var(--secondary-text-color);
    }
    .size-large .next-line {
      font-size: 1.3em;
    }
    .makruh-now {
      color: var(--warning-color, #f57c00);
      font-size: 0.9em;
      padding-top: 4px;
    }
    .ramadan {
      margin-bottom: 8px;
      padding: 8px 12px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: color-mix(in srgb, var(--primary-color) 14%, transparent);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 4px 12px;
    }
    .ramadan-title {
      display: flex;
      align-items: center;
      gap: 6px;
      font-weight: 600;
    }
    .ramadan-title ha-icon {
      --mdc-icon-size: 20px;
      color: var(--primary-color);
    }
    .night {
      font-weight: 400;
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .countdown {
      font-weight: 600;
      font-size: 1.1em;
    }
    .size-large .countdown {
      font-size: 1.5em;
    }
    .ramadan-times {
      display: flex;
      gap: 12px;
      width: 100%;
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .timeline {
      margin-top: 10px;
      padding: 0 4px;
    }
    .track {
      position: relative;
      height: 10px;
      border-radius: 5px;
      background: linear-gradient(
        to right,
        #1a237e 0%,
        #3949ab 20%,
        #ffb74d 28%,
        #81d4fa 40%,
        #81d4fa 65%,
        #ff8a65 76%,
        #3949ab 84%,
        #1a237e 100%
      );
      opacity: 0.9;
    }
    [dir="rtl"] .track {
      background: linear-gradient(
        to left,
        #1a237e 0%,
        #3949ab 20%,
        #ffb74d 28%,
        #81d4fa 40%,
        #81d4fa 65%,
        #ff8a65 76%,
        #3949ab 84%,
        #1a237e 100%
      );
    }
    .makruh {
      position: absolute;
      top: -2px;
      bottom: -2px;
      background: repeating-linear-gradient(
        45deg,
        var(--error-color, #c62828) 0 2px,
        transparent 2px 5px
      );
      border: 1px solid var(--error-color, #c62828);
      border-radius: 2px;
    }
    .tick {
      position: absolute;
      top: -3px;
      width: 2px;
      height: 16px;
      margin-inline-start: -1px;
      background: var(--secondary-text-color);
      opacity: 0.5;
    }
    .prayer-tick {
      opacity: 1;
      background: var(--primary-text-color);
    }
    .now {
      position: absolute;
      top: -5px;
      width: 4px;
      height: 20px;
      margin-inline-start: -2px;
      border-radius: 2px;
      background: var(--primary-color);
      box-shadow: 0 0 0 1px var(--card-background-color, #fff);
    }
    .tick-labels {
      position: relative;
      height: 1.4em;
      margin-top: 4px;
      font-size: 0.65em;
      color: var(--secondary-text-color);
    }
    .tick-labels span {
      position: absolute;
      transform: translateX(-50%);
      white-space: nowrap;
    }
    .tick-labels span:first-child {
      transform: none;
    }
    .tick-labels span:last-child {
      transform: translateX(-100%);
    }
    [dir="rtl"] .tick-labels span:last-child {
      transform: translateX(100%);
    }
    [dir="rtl"] .tick-labels span {
      transform: translateX(50%);
    }
    .legend {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 0.7em;
      color: var(--secondary-text-color);
    }
    .swatch {
      display: inline-block;
      width: 14px;
      height: 8px;
      background: repeating-linear-gradient(45deg, var(--error-color, #c62828) 0 2px, transparent 2px 5px);
      border: 1px solid var(--error-color, #c62828);
    }
    .fasting {
      margin-top: 8px;
      padding: 6px 4px 0;
      border-top: 1px solid var(--divider-color);
      font-size: 0.9em;
    }
    .fast_forbidden {
      color: var(--error-color, #c62828);
      font-weight: 600;
    }
    .fast_disliked {
      color: var(--warning-color, #f57c00);
    }
    .recommended {
      font-weight: 600;
    }
    .muted,
    .tomorrow {
      color: var(--secondary-text-color);
      font-weight: 400;
    }
    .info,
    .events {
      border-top: 1px solid var(--divider-color);
      margin-top: 8px;
      padding: 8px 4px 0;
    }
    .info {
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      gap: 8px;
    }
    .info-end {
      justify-self: end;
    }
    .info-end {
      display: flex;
      align-items: center;
      gap: 4px;
    }
    .section {
      display: block;
      font-size: 0.7em;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--secondary-text-color);
      margin-bottom: 2px;
    }
    .hijri {
      font-weight: 600;
    }
    .clock {
      font-size: 1.6em;
      font-weight: 300;
      font-variant-numeric: tabular-nums;
    }
    .size-large .clock {
      font-size: 2.4em;
    }
    .icon-button {
      background: none;
      border: none;
      border-radius: 50%;
      padding: 6px;
      color: var(--secondary-text-color);
      cursor: pointer;
      line-height: 0;
    }
    .icon-button:hover {
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
    }
    .icon-button:disabled {
      opacity: 0.4;
      cursor: default;
    }
    .event-list {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }
    .event {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-width: 110px;
    }
    .event-name {
      font-size: 0.85em;
      font-weight: 600;
    }
    .event-date {
      font-size: 0.75em;
      color: var(--secondary-text-color);
    }
    .qibla {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
    }
    .compass {
      width: 48px;
      height: 48px;
      flex-shrink: 0;
    }
    .zone {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      margin-inline-start: 6px;
      font-weight: 400;
      white-space: nowrap;
    }
    .zone ha-icon {
      --mdc-icon-size: 14px;
    }
    .track {
      cursor: pointer;
    }
    .pick-row {
      position: relative;
      height: 1.6em;
      margin-bottom: 2px;
    }
    .pick {
      position: absolute;
      bottom: 0;
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 0.75em;
      white-space: nowrap;
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
      transform: translateX(-50%);
    }
    .pick-start {
      transform: none;
    }
    .pick-end {
      transform: translateX(-100%);
    }
    [dir="rtl"] .pick-middle {
      transform: translateX(50%);
    }
    [dir="rtl"] .pick-start {
      transform: none;
    }
    [dir="rtl"] .pick-end {
      transform: translateX(100%);
    }
    .point {
      font-size: 8px;
      font-weight: bold;
      fill: var(--secondary-text-color);
    }
    .needle {
      stroke: var(--error-color, #c62828);
      stroke-width: 3;
      stroke-linecap: round;
    }
    .needle-head {
      fill: var(--error-color, #c62828);
    }
    .qibla-text {
      display: flex;
      flex-direction: column;
    }
    .degrees {
      font-size: 1.1em;
      font-weight: 700;
    }
    .cardinal {
      color: var(--secondary-text-color);
    }
    .month-header {
      display: flex;
      align-items: center;
      gap: 2px;
      padding-bottom: 8px;
    }
    .month-title {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }
    .month-title .title {
      font-weight: 600;
      font-size: 1.1em;
    }
    .month-title .sub {
      font-size: 0.8em;
      color: var(--secondary-text-color);
    }
    .table-wrap {
      overflow-x: auto;
    }
    table.month {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.85em;
      font-variant-numeric: tabular-nums;
    }
    table.month th,
    table.month td {
      padding: 3px 4px;
      text-align: center;
      border-bottom: 1px solid var(--divider-color);
      white-space: nowrap;
    }
    table.month thead th {
      font-size: 0.8em;
      text-transform: uppercase;
      color: var(--secondary-text-color);
      font-weight: 500;
    }
    table.month tbody th {
      text-align: start;
      font-weight: 600;
    }
    table.month .wd {
      font-weight: 400;
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    table.month .hijri-col {
      text-align: start;
      color: var(--secondary-text-color);
    }
    table.month small {
      display: block;
      font-size: 0.75em;
      color: var(--secondary-text-color);
    }
    table.month tr.friday {
      background: var(--secondary-background-color);
    }
    table.month tr.today {
      outline: 2px solid var(--primary-color);
      outline-offset: -2px;
    }
    @container (max-width: 420px) {
      table.month .hijri-col {
        display: none;
      }
    }
    .note {
      font-size: 0.75em;
      color: var(--secondary-text-color);
      padding-top: 6px;
    }
  `;
}

function currentLanguage(): string | undefined {
  const hass = (document.querySelector("home-assistant") as { hass?: HomeAssistant } | null)?.hass;
  return hass?.locale?.language ?? hass?.language ?? navigator.language;
}

declare global {
  interface Window {
    customCards?: Array<Record<string, unknown>>;
  }
}

// Guarded: the former Prayer Horizon Card may still be installed from HACS.
if (!customElements.get("muslim-calendar-card")) {
  customElements.define("muslim-calendar-card", MuslimCalendarCard);
}
/** Name of the former Prayer Horizon Card: dashboards saved with it keep working. */
if (!customElements.get("prayer-horizon-card")) {
  customElements.define("prayer-horizon-card", class extends MuslimCalendarCard {});
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "muslim-calendar-card")) {
  window.customCards.push({
    type: "muslim-calendar-card",
    name: "Muslim Calendar",
    // A getter, so the card picker shows it in the language of Home Assistant.
    get description() {
      return t(currentLanguage(), "description");
    },
    preview: true,
    documentationURL: "https://github.com/lunarok/muslim_calendar",
  });
}
