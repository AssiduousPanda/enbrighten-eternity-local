"""Sensor platform for Enbrighten Eternity Local diagnostics."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import EnbrightenCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Enbrighten Eternity diagnostics sensor."""
    coordinator: EnbrightenCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EnbrightenDiagnosticsSensor(coordinator)])


class EnbrightenDiagnosticsSensor(CoordinatorEntity[EnbrightenCoordinator], SensorEntity):
    """Exposes raw dp106 hex payload, active bulb count, connection state, and roof zones."""

    _attr_has_entity_name = False
    _attr_name = "Eternity Eave Lights Diagnostics"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:lan-connect"

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        """Initialize diagnostics sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_diagnostics"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, coordinator.device_id)})

    @property
    def native_value(self) -> str:
        """Return connection state."""
        return "connected" if self.coordinator.client.connected else "disconnected"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose full dp106 payload, bulb count, DPs, zones, scenes, and calibration state."""
        return self.coordinator.build_snapshot()
