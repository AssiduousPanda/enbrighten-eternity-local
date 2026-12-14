"""Diagnostics support for Enbrighten Eternity Local."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_LOCAL_KEY, DOMAIN
from .coordinator import EnbrightenCoordinator

TO_REDACT = {CONF_LOCAL_KEY, "local_key", "password", "access_secret"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, Any]:
    """Return diagnostics for a config entry with sensitive keys redacted."""
    coordinator: EnbrightenCoordinator = hass.data[DOMAIN][entry.entry_id]
    return {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "snapshot": coordinator.build_snapshot(),
    }
