"""Number platform for Enbrighten Eternity Local (speed, block_size, strand_length)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MAX_BLOCK_SIZE, MAX_BULBS, MIN_BLOCK_SIZE, MIN_BULBS
from .coordinator import EnbrightenCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Enbrighten Eternity number entities."""
    coordinator: EnbrightenCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            EnbrightenSpeedNumber(coordinator),
            EnbrightenBlockSizeNumber(coordinator),
            EnbrightenStrandLengthNumber(coordinator),
        ]
    )


class _BaseEnbrightenNumber(CoordinatorEntity[EnbrightenCoordinator], NumberEntity):
    """Base class for Enbrighten number entities."""

    _attr_has_entity_name = False
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: EnbrightenCoordinator, suffix: str, name: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_{suffix}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, coordinator.device_id)})


class EnbrightenSpeedNumber(_BaseEnbrightenNumber):
    """Animation speed (0..100%), where 0% freezes motion."""

    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_icon = "mdi:speedometer"

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        super().__init__(coordinator, "speed", "Eternity Eave Lights Speed")

    @property
    def native_value(self) -> float:
        """Return current speed percentage."""
        return float(self.coordinator.state.speed)

    async def async_set_native_value(self, value: float) -> None:
        """Set animation speed (0 freezes motion)."""
        await self.coordinator.async_set_speed(int(value))


class EnbrightenBlockSizeNumber(_BaseEnbrightenNumber):
    """Pucks per color block (1..20) for Alternating and Color Blocks modes."""

    _attr_native_min_value = MIN_BLOCK_SIZE
    _attr_native_max_value = MAX_BLOCK_SIZE
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "pucks"
    _attr_icon = "mdi:view-grid-outline"

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        super().__init__(coordinator, "block_size", "Eternity Eave Lights Block Size")

    @property
    def native_value(self) -> float:
        """Return current block size."""
        return float(self.coordinator.block_size)

    async def async_set_native_value(self, value: float) -> None:
        """Update block size and re-apply static block pattern."""
        await self.coordinator.async_set_static_block_pattern(
            colors=self.coordinator.state.colors,
            block_size=int(value),
        )


class EnbrightenStrandLengthNumber(_BaseEnbrightenNumber):
    """Total active bulb count (1..200) synced with controller flash memory."""

    _attr_native_min_value = MIN_BULBS
    _attr_native_max_value = MAX_BULBS
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "bulbs"
    _attr_icon = "mdi:led-strip-variant"

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        super().__init__(coordinator, "strand_length", "Eternity Eave Lights Strand Length")

    @property
    def native_value(self) -> float:
        """Return current strand length."""
        return float(self.coordinator.strand_length)

    async def async_set_native_value(self, value: float) -> None:
        """Persist new strand length to controller flash."""
        await self.coordinator.async_set_strand_length(int(value))
