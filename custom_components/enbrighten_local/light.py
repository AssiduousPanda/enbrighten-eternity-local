"""Light platform for Enbrighten Eternity Local."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    HARDWARE_EFFECT_NAMES,
    KELVIN_MAX,
    KELVIN_MIN,
    STATIC_PATTERN_ALTERNATING,
    STATIC_PATTERN_COLOR_BLOCKS,
    STATIC_PATTERNS,
)
from .coordinator import EnbrightenCoordinator
from .protocol_dp106 import clamp


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Enbrighten Eternity Light entity."""
    coordinator: EnbrightenCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EnbrightenEternityLight(coordinator)])


class EnbrightenEternityLight(CoordinatorEntity[EnbrightenCoordinator], LightEntity):
    """Master light entity for Enbrighten Eternity Eave Lights."""

    _attr_has_entity_name = False
    _attr_name = "Eternity Eave Lights"
    _attr_supported_color_modes = {ColorMode.RGB, ColorMode.COLOR_TEMP}
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_min_color_temp_kelvin = KELVIN_MIN
    _attr_max_color_temp_kelvin = KELVIN_MAX

    def __init__(self, coordinator: EnbrightenCoordinator) -> None:
        """Initialize the light entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_light"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="Eternity Eave Lights",
            manufacturer="Enbrighten (Jasco)",
            model="Eternity Eave Lights (Tuya v3.5 Local)",
            sw_version="dp106-local",
        )

    @property
    def is_on(self) -> bool:
        """Return True if lights are powered on."""
        return bool(self.coordinator.state.power)

    @property
    def brightness(self) -> int:
        """Return brightness scaled to 1..255."""
        return clamp(round((self.coordinator.state.brightness / 100.0) * 255), 1, 255)

    @property
    def color_mode(self) -> ColorMode:
        """Return active color mode."""
        if self.coordinator.state.kelvin is not None:
            return ColorMode.COLOR_TEMP
        return ColorMode.RGB

    @property
    def rgb_color(self) -> tuple[int, int, int]:
        """Return primary RGB color."""
        colors = self.coordinator.state.colors
        return colors[0] if colors else (255, 255, 255)

    @property
    def color_temp_kelvin(self) -> int | None:
        """Return Kelvin color temperature (2200K..6000K)."""
        return self.coordinator.state.kelvin

    @property
    def effect_list(self) -> list[str]:
        """Return all 21 hardware modes, static patterns, and saved scenes."""
        scene_names = [
            name
            for name in self.coordinator.all_scenes
            if name not in HARDWARE_EFFECT_NAMES and name not in STATIC_PATTERNS
        ]
        return [*HARDWARE_EFFECT_NAMES, *STATIC_PATTERNS, *scene_names]

    @property
    def effect(self) -> str | None:
        """Return currently active effect, static pattern, or scene."""
        if self.coordinator.active_scene:
            return self.coordinator.active_scene
        if self.coordinator.active_pattern:
            return self.coordinator.active_pattern
        return self.coordinator.state.effect_name

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on or update brightness, RGB, Kelvin, or effect."""
        bright_pct: int | None = None
        if ATTR_BRIGHTNESS in kwargs:
            bright_pct = clamp(round((kwargs[ATTR_BRIGHTNESS] / 255.0) * 100), 1, 100)

        if ATTR_EFFECT in kwargs:
            effect_name = kwargs[ATTR_EFFECT]
            if effect_name in self.coordinator.all_scenes:
                await self.coordinator.async_apply_scene(effect_name)
                if bright_pct is not None:
                    await self.coordinator.async_set_brightness(bright_pct)
                return
            if effect_name == STATIC_PATTERN_ALTERNATING:
                await self.coordinator.async_set_static_block_pattern(
                    colors=self.coordinator.state.colors,
                    block_size=1,
                    brightness=bright_pct,
                )
                return
            if effect_name == STATIC_PATTERN_COLOR_BLOCKS:
                await self.coordinator.async_set_static_block_pattern(
                    colors=self.coordinator.state.colors,
                    block_size=max(2, self.coordinator.block_size),
                    brightness=bright_pct,
                )
                return
            await self.coordinator.async_set_hardware_scene(
                effect=effect_name,
                brightness=bright_pct,
            )
            return

        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            await self.coordinator.async_set_kelvin(int(kwargs[ATTR_COLOR_TEMP_KELVIN]))
            if bright_pct is not None:
                await self.coordinator.async_set_brightness(bright_pct)
            return

        if ATTR_RGB_COLOR in kwargs:
            rgb = tuple(int(c) for c in kwargs[ATTR_RGB_COLOR])
            await self.coordinator.async_set_hardware_scene(
                effect="Solid",
                colors=[rgb],  # type: ignore[list-item]
                brightness=bright_pct,
            )
            return

        if bright_pct is not None:
            await self.coordinator.async_set_brightness(bright_pct)
        else:
            await self.coordinator.async_set_power(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the light strip."""
        await self.coordinator.async_set_power(False)
