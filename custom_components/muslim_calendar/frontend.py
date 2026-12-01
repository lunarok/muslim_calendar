"""Serve the Muslim Calendar card and load it in the Home Assistant frontend.

The card is built with esbuild into ``www/muslim-calendar-card.js`` and shipped
with the integration, so nobody has to add a Lovelace resource by hand.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

WWW = Path(__file__).parent / "www"
STATIC_URL = "/muslim_calendar_static"
CARD_FILE = "muslim-calendar-card.js"


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Serve ``www/`` and add the card module to every frontend page."""
    card = WWW / CARD_FILE
    if not card.is_file():
        _LOGGER.warning("Muslim Calendar card not found at %s, run `npm run build`", card)
        return
    version = await hass.async_add_executor_job(_file_hash, card)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(WWW), cache_headers=True)]
    )
    if "frontend" not in hass.config.components:
        return
    # Imported here: frontend is an after-dependency, absent in some setups.
    from homeassistant.components.frontend import add_extra_js_url  # noqa: PLC0415

    add_extra_js_url(hass, f"{STATIC_URL}/{CARD_FILE}?v={version}")
