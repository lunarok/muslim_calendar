"""Every main translation file has the same keys; the others are subsets."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from custom_components.muslim_calendar.const import CALC_METHODS
from custom_components.muslim_calendar.sensor import SENSORS

TRANSLATIONS = Path(__file__).parent.parent / "custom_components/muslim_calendar/translations"
MAIN = ("en", "fr", "ar", "id")
OTHERS = ("de", "es", "fa", "it", "ms", "tr", "ur", "zh")


def _keys(data: dict, prefix: str = "") -> set[str]:
    keys = set()
    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else key
        keys |= _keys(value, path) if isinstance(value, dict) else {path}
    return keys


def _load(lang: str) -> dict:
    return json.loads((TRANSLATIONS / f"{lang}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("lang", MAIN)
def test_same_keys_as_english(lang: str) -> None:
    assert _keys(_load(lang)) == _keys(_load("en"))


@pytest.mark.parametrize("lang", OTHERS)
def test_no_unknown_key(lang: str) -> None:
    """Partial languages fall back to English for missing labels."""
    assert _keys(_load(lang)) <= _keys(_load("en"))


def test_every_sensor_and_method_is_named() -> None:
    en = _load("en")
    assert {d.translation_key for d in SENSORS} == set(en["entity"]["sensor"])
    assert set(en["selector"]["method"]["options"]) == set(CALC_METHODS)


def test_options_of_3_0_are_named() -> None:
    """Prayers and moments of the actions, calls of the notification (3.0)."""
    from custom_components.muslim_calendar.const import (
        NOTIFY_CALLS,
        RULE_MOMENTS,
        RULE_PRAYERS,
    )

    for lang in MAIN:
        selector = _load(lang)["selector"]
        assert set(selector["prayer"]["options"]) == set(RULE_PRAYERS)
        assert set(selector["moment"]["options"]) == set(RULE_MOMENTS)
        assert set(selector["notify_calls"]["options"]) == set(NOTIFY_CALLS)
