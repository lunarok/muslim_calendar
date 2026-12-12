/**
 * Month view: the timetable of a Gregorian month, as the ones mosques print.
 *
 * The times come from the ``muslim_calendar.get_times`` action, so the card
 * shows exactly what the integration computes (method, adjustments, iqamah,
 * Jumu'a, corrected month starts), with nothing computed twice.
 */

import { isRtl, t } from "./i18n";
import { escapeHtml, inZone, parseHijri, type TableDay, tableColumns, type TimeKey } from "./logic";

export interface MonthTable {
  location: string;
  method: string;
  days: TableDay[];
}

export interface Caller {
  callWS<T>(message: Record<string, unknown>): Promise<T>;
}

/** Times of ``days`` days from ``first`` (YYYY-MM-DD) for one location. */
export async function fetchMonth(hass: Caller, device: string | undefined, first: string, days: number): Promise<MonthTable> {
  const result = await hass.callWS<{ response: { locations: { name: string; method: string; days: TableDay[] }[] } }>({
    type: "call_service",
    domain: "muslim_calendar",
    service: "get_times",
    service_data: { ...(device ? { device_id: [device] } : {}), date: first, days },
    return_response: true,
  });
  const location = result.response.locations[0];
  return { location: location?.name ?? "", method: location?.method ?? "", days: location?.days ?? [] };
}

/** "12 Rajab" from "12-07-1448", in the language of the card. */
export function hijriShort(lang: string | undefined, value: string): string {
  const h = parseHijri(value);
  return h ? `${h.day} ${t(lang, `month.${h.month}`)}` : value;
}

/** "Jumada al-Akhirah – Rajab 1448 AH": the Hijri months a table covers. */
export function hijriSpan(lang: string | undefined, days: TableDay[]): string {
  const first = parseHijri(days[0]?.hijri);
  const last = parseHijri(days[days.length - 1]?.hijri);
  if (!first || !last) return "";
  const ah = t(lang, "ah");
  const month = (m: number) => t(lang, `month.${m}`);
  if (first.month === last.month && first.year === last.year) return `${month(first.month)} ${first.year} ${ah}`;
  if (first.year === last.year) return `${month(first.month)} – ${month(last.month)} ${last.year} ${ah}`;
  return `${month(first.month)} ${first.year} – ${month(last.month)} ${last.year} ${ah}`;
}

export function monthTitle(lang: string | undefined, first: Date): string {
  const title = first.toLocaleDateString(lang, { month: "long", year: "numeric" });
  return title.charAt(0).toLocaleUpperCase(lang) + title.slice(1);
}

/** Time of a cell: the Jumu'a replaces Dhuhr on Fridays when asked. */
export function cellTime(day: TableDay, key: Exclude<TimeKey, "tahajjud">, jumua: boolean): string {
  if (key === "dhuhr" && jumua && day.jumua) return day.jumua;
  return day[key] ?? "";
}

/** A standalone page with the table, for the print dialog of the browser. */
export function printPage(
  lang: string | undefined,
  first: Date,
  table: MonthTable,
  times: TimeKey[],
  options: { iqamah: boolean; jumua: boolean; title?: string; subtitle?: string },
): string {
  const columns = tableColumns(times);
  const today = inZone(new Date());
  const todayIso = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
  const head = columns.map((key) => `<th>${escapeHtml(t(lang, key))}</th>`).join("");
  const rows = table.days
    .map((day) => {
      const date = new Date(`${day.date}T12:00:00`);
      const weekday = date.toLocaleDateString(lang, { weekday: "short" });
      const cells = columns
        .map((key) => {
          const iqamah = options.iqamah ? day.iqamah?.[key] : undefined;
          const time = escapeHtml(cellTime(day, key, options.jumua));
          return `<td>${time}${iqamah ? `<small>${escapeHtml(iqamah)}</small>` : ""}</td>`;
        })
        .join("");
      const classes = [day.weekday === "friday" ? "friday" : "", day.date === todayIso ? "today" : ""].join(" ").trim();
      return `<tr class="${classes}"><th>${date.getDate()}</th><td class="wd">${escapeHtml(weekday)}</td><td class="hijri">${escapeHtml(hijriShort(lang, day.hijri))}</td>${cells}</tr>`;
    })
    .join("");
  const title = `${t(lang, "timetable")} · ${options.title ?? monthTitle(lang, first)}`;
  const subtitle = [table.location, options.subtitle ?? hijriSpan(lang, table.days)].filter(Boolean).map(escapeHtml).join(" · ");
  const notes = [options.jumua ? t(lang, "print_jumua_note") : "", options.iqamah ? t(lang, "print_iqamah_note") : ""]
    .filter(Boolean)
    .map((note) => `<p class="note">${escapeHtml(note)}</p>`)
    .join("");
  return `<!DOCTYPE html>
<html lang="${escapeHtml(lang ?? "en")}" dir="${isRtl(lang) ? "rtl" : "ltr"}">
<head><meta charset="utf-8"><title>${escapeHtml(title)}</title>
<style>
  @page { size: A4 portrait; margin: 12mm; }
  body { font-family: system-ui, sans-serif; color: #111; margin: 0; }
  h1 { font-size: 18pt; margin: 0 0 2mm; }
  .sub { font-size: 11pt; color: #444; margin: 0 0 4mm; }
  table { width: 100%; border-collapse: collapse; font-size: 9.5pt; font-variant-numeric: tabular-nums; }
  th, td { border: 0.5pt solid #999; padding: 1.2mm 1.5mm; text-align: center; }
  thead th { background: #e8e8e8; }
  td.wd, td.hijri { text-align: start; }
  tr.friday { background: #f2f2f2; font-weight: 600; }
  tr.today { outline: 1.5pt solid #000; }
  small { display: block; font-size: 7.5pt; color: #555; font-weight: 400; }
  .note { font-size: 8pt; color: #555; margin: 2mm 0 0; }
  footer { font-size: 8pt; color: #777; margin-top: 3mm; }
</style></head>
<body>
<h1>${escapeHtml(title)}</h1>
<p class="sub">${subtitle}</p>
<table><thead><tr><th>#</th><th></th><th>${escapeHtml(t(lang, "hijri_date"))}</th>${head}</tr></thead>
<tbody>${rows}</tbody></table>
${notes}
<footer>Muslim Calendar${table.method ? ` · ${escapeHtml(table.method)}` : ""}</footer>
</body></html>`;
}

/** Print a page without leaving the dashboard: through a hidden frame. */
export function printHtml(page: string): void {
  const frame = document.createElement("iframe");
  frame.setAttribute("aria-hidden", "true");
  Object.assign(frame.style, { position: "fixed", right: "0", bottom: "0", width: "0", height: "0", border: "0" });
  document.body.appendChild(frame);
  const doc = frame.contentDocument;
  const win = frame.contentWindow;
  if (!doc || !win) {
    frame.remove();
    return;
  }
  doc.open();
  doc.write(page);
  doc.close();
  win.focus();
  // Removed once the dialog is closed (print() blocks in most browsers).
  win.addEventListener("afterprint", () => frame.remove());
  setTimeout(() => {
    win.print();
    setTimeout(() => frame.remove(), 60_000);
  }, 50);
}
