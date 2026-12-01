/**
 * Muslim Calendar card: prayer times of the day, next prayer, Hijri date,
 * next Islamic events and Qibla compass.
 *
 * Shipped with the muslim_calendar integration and loaded automatically.
 * It reads the entities of one Muslim Calendar device by their translation
 * key, so renamed entities keep working. Formerly the Prayer Horizon Card
 * (custom:prayer-horizon-card), a name still accepted.
 */

import { LitElement, css, html, nothing, svg, type PropertyValues } from "lit";
import { isRtl, t } from "./i18n";

const DOMAIN = "muslim_calendar";
const DAY_TIMES = ["fajr", "shuruq", "dhuhr", "asr", "maghrib", "isha"] as const;
const PRAYERS = new Set(["fajr", "dhuhr", "asr", "maghrib", "isha"]);

interface HassEntity {
  entity_id: string;
  state: string;
  attributes: Record<string, unknown>;
}

interface HassEntityEntry {
  entity_id: string;
  device_id?: string | null;
  platform?: string;
  translation_key?: string | null;
}

interface HomeAssistant {
  states: Record<string, HassEntity>;
  entities?: Record<string, HassEntityEntry>;
  devices?: Record<string, { id: string; name?: string | null; name_by_user?: string | null }>;
  locale?: { language?: string; time_format?: string };
  language?: string;
}

export interface MuslimCalendarCardConfig {
  type: string;
  device?: string;
  show_clock?: boolean;
  show_events?: boolean;
  show_qibla?: boolean;
}

/** entity_id of each entity of a device, by translation key. */
export function deviceEntities(hass: HomeAssistant, deviceId?: string): Record<string, string> {
  const result: Record<string, string> = {};
  const entries = Object.values(hass.entities ?? {}).filter((e) => e.platform === DOMAIN);
  const device = deviceId || entries.find((e) => e.device_id)?.device_id;
  for (const entry of entries) {
    if (device && entry.device_id !== device) continue;
    if (entry.translation_key && !(entry.translation_key in result)) {
      result[entry.translation_key] = entry.entity_id;
    }
  }
  return result;
}

function parseTime(state: string | undefined): Date | undefined {
  if (!state || state === "unknown" || state === "unavailable") return undefined;
  const date = new Date(state);
  return isNaN(date.getTime()) ? undefined : date;
}

function cardinal(degrees: number): string {
  const points = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
  return points[Math.round(degrees / 22.5) % 16];
}

export class MuslimCalendarCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
  };

  hass?: HomeAssistant;
  private _config?: MuslimCalendarCardConfig;
  private _timer?: number;

  setConfig(config: MuslimCalendarCardConfig): void {
    this._config = config;
  }

  getCardSize(): number {
    return 4;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  static getStubConfig(): Partial<MuslimCalendarCardConfig> {
    return {};
  }

  /** The visual editor: Home Assistant builds the form from this schema. */
  static getConfigForm() {
    return {
      schema: [
        { name: "device", selector: { device: { integration: DOMAIN } } },
        {
          type: "grid",
          name: "",
          schema: [
            { name: "show_clock", selector: { boolean: {} } },
            { name: "show_events", selector: { boolean: {} } },
            { name: "show_qibla", selector: { boolean: {} } },
          ],
        },
      ],
      computeLabel: (field: { name: string }) => t(currentLanguage(), field.name),
    };
  }

  connectedCallback(): void {
    super.connectedCallback();
    // Redraw each minute: active prayer, countdown and clock.
    this._timer = window.setInterval(() => this.requestUpdate(), 30_000);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    window.clearInterval(this._timer);
  }

  protected shouldUpdate(changed: PropertyValues): boolean {
    if (changed.has("_config") || !changed.has("hass")) return true;
    const old = changed.get("hass") as HomeAssistant | undefined;
    if (!old || !this.hass) return true;
    const ids = Object.values(deviceEntities(this.hass, this._config?.device));
    return ids.some((id) => old.states[id] !== this.hass!.states[id]);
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

  protected render() {
    if (!this._config || !this.hass) return nothing;
    const ids = deviceEntities(this.hass, this._config.device);
    const state = (key: string) => (ids[key] ? this.hass!.states[ids[key]] : undefined);
    if (!Object.keys(ids).length) {
      return html`<ha-card><div class="empty">${this._t("not_found")}</div></ha-card>`;
    }
    const now = new Date();
    const times = DAY_TIMES.map((key) => ({ key, at: parseTime(state(key)?.state) }));
    let current = -1;
    times.forEach(({ at }, i) => {
      if (at && at <= now) current = i;
    });
    const next = state("next_prayer");
    const nextKey = (next?.attributes.next_prayer_key as string) ?? "";
    const nextAt = parseTime(next?.attributes.next_prayer_timestamp as string);

    return html`
      <ha-card dir=${isRtl(this._lang) ? "rtl" : "ltr"}>
        <div class="card">
          <div class="prayers">
            ${times.map(
              ({ key, at }, i) => html`
                <div
                  class="prayer ${i === current ? "current" : ""} ${key === nextKey && PRAYERS.has(key) ? "next" : ""}"
                >
                  <span class="label">${this._t(key)}</span>
                  <span class="time">${this._time(at)}</span>
                </div>
              `,
            )}
          </div>
          ${nextAt ? this._renderNext(nextKey, nextAt, now) : nothing}
          ${this._renderInfo(state("hijri_date"), now)}
          ${this._config.show_events === false ? nothing : this._renderEvents(state("events"), now)}
          ${this._config.show_qibla === false ? nothing : this._renderQibla(state("qibla_direction"))}
        </div>
      </ha-card>
    `;
  }

  private _renderNext(key: string, at: Date, now: Date) {
    const minutes = Math.max(0, Math.ceil((at.getTime() - now.getTime()) / 60_000));
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    const time = h
      ? this._t("hours", { h: String(h), m: String(m).padStart(2, "0") })
      : this._t("minutes", { m: String(m) });
    return html`<div class="next-line">${this._t("next_prayer", { prayer: this._t(key), time })}</div>`;
  }

  private _renderInfo(hijri: HassEntity | undefined, now: Date) {
    let text = hijri?.state ?? "";
    const day = hijri?.attributes.hijri_day;
    const month = hijri?.attributes.hijri_month;
    const year = hijri?.attributes.hijri_year;
    if (day && month && year) text = `${day} ${this._t(`month.${month}`)} ${year} ${this._t("ah")}`;
    return html`
      <div class="info">
        <div>
          <span class="section">${this._t("hijri_date")}</span>
          <span class="hijri">${text || "—"}</span>
        </div>
        ${this._config?.show_clock === false ? nothing : html`<span class="clock">${this._time(now)}</span>`}
      </div>
    `;
  }

  private _renderEvents(events: HassEntity | undefined, now: Date) {
    if (!events) return nothing;
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const upcoming = Object.entries(events.attributes)
      .filter(([name, value]) => name.startsWith("event_") && typeof value === "string" && value)
      // event_eid_al-adha -> eid_al_adha: label keys use underscores only
      .map(([name, value]) => ({ key: name.slice(6).replace(/-/g, "_"), date: new Date(`${value}T00:00:00`) }))
      .filter((ev) => !isNaN(ev.date.getTime()) && ev.date >= today)
      .sort((a, b) => a.date.getTime() - b.date.getTime())
      .slice(0, 2);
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

  static styles = css`
    :host {
      display: block;
    }
    .card {
      padding: 12px;
    }
    .empty {
      padding: 16px;
      color: var(--secondary-text-color);
    }
    .prayers {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 4px;
    }
    .prayer {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 8px 4px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: var(--secondary-background-color);
      border: 2px solid transparent;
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
    }
    .time {
      font-size: 1.1em;
      font-weight: 600;
      margin-top: 2px;
      color: var(--primary-text-color);
    }
    .prayer.current .label,
    .prayer.current .time {
      color: var(--text-primary-color, #fff);
    }
    .next-line {
      text-align: center;
      padding: 8px 0 0;
      color: var(--secondary-text-color);
    }
    .info,
    .events,
    .qibla {
      border-top: 1px solid var(--divider-color);
      margin-top: 8px;
      padding: 8px 4px 0;
    }
    .info {
      display: flex;
      justify-content: space-between;
      align-items: center;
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
    }
    .event-list {
      display: flex;
      gap: 12px;
    }
    .event {
      display: flex;
      flex-direction: column;
      flex: 1;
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
      gap: 12px;
    }
    .compass {
      width: 70px;
      height: 70px;
      flex-shrink: 0;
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
      font-size: 1.3em;
      font-weight: 700;
    }
    .cardinal {
      color: var(--secondary-text-color);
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
