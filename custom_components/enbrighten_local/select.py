"""Select platform for Enbrighten Eternity Local scenes."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import EnbrightenCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Enbrighten Eternity scene selector."""
    coordinator: EnbrightenCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EnbrightenSceneSelect(coordinator)])


class EnbrightenSceneSelect(CoordinatorEntity[EnbrightenCoordinator], SelectEntity):
    """Quick selector for built-in architectural presets and saved custom scenes."""

    _attr_has_entity_name = False
    _attr_name = "Eternity Eave Lights Scene"
    _attr_icon = "mdi:palette-swatch"

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        """Initialize the scene selector."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_scene"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, coordinator.device_id)})

    @property
    def options(self) -> list[str]:
        """Return all available scene names."""
        return list(self.coordinator.all_scenes.keys())

    @property
    def current_option(self) -> str | None:
        """Return currently active scene name."""
        return self.coordinator.active_scene

    async def async_select_option(self, option: str) -> None:
        """Activate the selected scene."""
        await self.coordinator.async_apply_scene(option)
