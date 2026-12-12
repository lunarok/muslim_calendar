/**
 * Visual editor of the card: Home Assistant builds the form from this schema
 * (``getConfigForm``), in the language of Home Assistant.
 */

import { t } from "./i18n";
import { DOMAIN, RAMADAN_MODES, SIZES, TIME_KEYS, VIEWS } from "./logic";

/** Every option of the editor: each one has a label in i18n.ts (checked by the tests). */
export const EDITOR_FIELDS = [
  "device",
  "view",
  "size",
  "times",
  "show_iqamah",
  "show_jumua",
  "show_location",
  "show_clock",
  "show_timeline",
  "show_makruh",
  "show_fasting",
  "ramadan_mode",
  "show_events",
  "events_count",
  "show_qibla",
] as const;

/** Section titles of the editor. */
export const EDITOR_SECTIONS = ["section.times", "section.display", "section.ramadan"] as const;

export function configForm(lang: string | undefined) {
  const options = (keys: readonly string[], prefix: string) =>
    keys.map((value) => ({ value, label: t(lang, `${prefix}${value}`) }));
  const toggle = (name: string) => ({ name, selector: { boolean: {} } });
  return {
    schema: [
      { name: "device", selector: { device: { integration: DOMAIN } } },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "view", selector: { select: { mode: "dropdown", options: options(VIEWS, "view.") } } },
          { name: "size", selector: { select: { mode: "dropdown", options: options(SIZES, "size.") } } },
        ],
      },
      {
        type: "expandable",
        name: "times_section",
        flatten: true,
        title: t(lang, "section.times"),
        schema: [
          {
            name: "times",
            selector: { select: { multiple: true, mode: "list", options: options(TIME_KEYS, "") } },
          },
          { type: "grid", name: "", schema: [toggle("show_iqamah"), toggle("show_jumua")] },
        ],
      },
      {
        type: "expandable",
        name: "display_section",
        flatten: true,
        title: t(lang, "section.display"),
        schema: [
          {
            type: "grid",
            name: "",
            schema: [
              toggle("show_location"),
              toggle("show_clock"),
              toggle("show_timeline"),
              toggle("show_makruh"),
              toggle("show_events"),
              toggle("show_qibla"),
            ],
          },
          { name: "events_count", selector: { number: { min: 1, max: 5, mode: "slider" } } },
        ],
      },
      {
        type: "expandable",
        name: "ramadan_section",
        flatten: true,
        title: t(lang, "section.ramadan"),
        schema: [
          {
            name: "ramadan_mode",
            selector: { select: { mode: "dropdown", options: options(RAMADAN_MODES, "ramadan_mode.") } },
          },
          toggle("show_fasting"),
        ],
      },
    ],
    computeLabel: (field: { name: string }) => t(lang, field.name),
    computeHelper: (field: { name: string }) => {
      const key = `help.${field.name}`;
      const text = t(lang, key);
      return text === key ? undefined : text;
    },
  };
}
