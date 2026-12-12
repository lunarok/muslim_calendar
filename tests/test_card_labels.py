"""Every label the card can ask for exists in en, fr, id and ar.

The card falls back to the raw key (``event.laylat_al-barahah``) when a label
is missing, so a key that drifts from the integration shows up on dashboards.
This test reads card/src/*.ts as text: no Node needed.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from custom_components.muslim_calendar.const import (
    DAY_TIMES,
    EXTRA_DAY_EVENTS,
    ISLAMIC_EVENTS,
    ISLAMIC_PERIODS,
    WEEKDAY_EVENTS,
)
from custom_components.muslim_calendar.sensor import event_attribute_key

CARD = Path(__file__).parent.parent / "card/src"
MAIN = ("en", "fr", "id", "ar")


def _labels() -> dict[str, set[str]]:
    source = (CARD / "i18n.ts").read_text(encoding="utf-8")
    blocks = {"en": re.search(r"const EN: Strings = \{(.*?)\n\};", source, re.S)}
    for lang in MAIN[1:]:
        blocks[lang] = re.search(rf"\n  {lang}: \{{(.*?)\n  \}},", source, re.S)
    return {
        lang: set(re.findall(r'^\s+"?([\w.\-]+)"?\s*:', match.group(1), re.M))
        for lang, match in blocks.items()
    }


def _wanted() -> set[str]:
    card = (CARD / "muslim-calendar-card.ts").read_text(encoding="utf-8")
    keys = set(re.findall(r'_t\("([\w.\-]+)"', card))
    names = [ev["name"] for ev in ISLAMIC_EVENTS.values()]
    names += [period[3]["name"] for period in ISLAMIC_PERIODS]
    names += [p[3]["name"] for periods in EXTRA_DAY_EVENTS.values() for p in periods]
    names += [info["name"] for info in WEEKDAY_EVENTS.values()]
    # The card turns the hyphens of the attribute key into underscores.
    keys |= {f"event.{event_attribute_key(name).replace('-', '_')}" for name in names}
    keys |= {f"month.{month}" for month in range(1, 13)}
    keys |= set(DAY_TIMES)
    return keys


@pytest.mark.parametrize("lang", MAIN)
def test_card_has_every_label(lang: str) -> None:
    assert sorted(_wanted() - _labels()[lang]) == []


def test_main_languages_have_the_same_labels() -> None:
    labels = _labels()
    for lang in MAIN[1:]:
        assert labels[lang] == labels["en"], lang
