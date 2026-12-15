"""Enbrighten Eternity Local Home Assistant Integration."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import (
    DOMAIN,
    FRONTEND_CARD_FILENAME,
    FRONTEND_CARD_URL,
    FRONTEND_CARD_VERSIONED_URL,
    PLATFORMS,
    SERVICE_CANCEL_CALIBRATION,
    SERVICE_COMMIT_CALIBRATION,
    SERVICE_DELETE_SCENE,
    SERVICE_RUN_CUSTOM_ANIMATION,
    SERVICE_SAVE_SCENE,
    SERVICE_SAVE_ZONE_MAP,
    SERVICE_SET_HARDWARE_SCENE,
    SERVICE_SET_PER_BULB_FRAME,
    SERVICE_SET_STATIC_BLOCK_PATTERN,
    SERVICE_START_CALIBRATION,
    SERVICE_STEP_CALIBRATION,
    SERVICE_UPDATE_SCENE,
)
from .coordinator import EnbrightenCoordinator

_LOGGER = logging.getLogger(__name__)


def _get_coordinators(hass: HomeAssistant) -> list[EnbrightenCoordinator]:
    """Return all active EnbrightenCoordinator instances."""
    return [
        coord
        for coord in hass.data.get(DOMAIN, {}).values()
        if isinstance(coord, EnbrightenCoordinator)
    ]


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Serve enbrighten-studio-card.js statically and register Lovelace resource."""
    if hass.data.setdefault(DOMAIN, {}).get("_frontend_registered"):
        return

    card_path = Path(__file__).parent / "www" / FRONTEND_CARD_FILENAME
    if card_path.exists() and hasattr(hass, "http"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(FRONTEND_CARD_URL, str(card_path), cache_headers=False)]
        )

    # Inject versioned JS module directly into HA frontend (guarantees cache-busting on desktop & Companion app)
    add_extra_js_url(hass, FRONTEND_CARD_VERSIONED_URL)

    # Also keep Lovelace storage resources in sync if present
    lovelace = hass.data.get("lovelace")
    resources = getattr(lovelace, "resources", None) if lovelace else None
    if resources is not None and hasattr(resources, "async_items"):
        try:
            if not getattr(resources, "loaded", True) and hasattr(resources, "async_load"):
                await resources.async_load()
            items = list(resources.async_items())
            existing = next(
                (item for item in items if str(item.get("url", "")).startswith(FRONTEND_CARD_URL)),
                None,
            )
            if existing is None:
                await resources.async_create_item(
                    {"res_type": "module", "url": FRONTEND_CARD_VERSIONED_URL}
                )
            elif existing.get("url") != FRONTEND_CARD_VERSIONED_URL and hasattr(
                resources, "async_update_item"
            ):
                await resources.async_update_item(
                    existing["id"],
                    {"res_type": "module", "url": FRONTEND_CARD_VERSIONED_URL},
                )
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Could not sync Lovelace resource URL: %s", err)

    hass.data[DOMAIN]["_frontend_registered"] = True


def _register_services(hass: HomeAssistant) -> None:
    """Register all Enbrighten Local custom services."""
    if hass.services.has_service(DOMAIN, SERVICE_SET_HARDWARE_SCENE):
        return

    async def handle_set_hardware_scene(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_set_hardware_scene(
                effect=call.data.get("effect"),
                colors=call.data.get("colors"),
                speed=call.data.get("speed"),
                brightness=call.data.get("brightness"),
                bulb_mask=call.data.get("bulb_mask"),
            )

    async def handle_set_static_block_pattern(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_set_static_block_pattern(
                colors=call.data["colors"],
                block_size=call.data.get("block_size", 1),
                brightness=call.data.get("brightness"),
                bulb_mask=call.data.get("bulb_mask"),
            )

    async def handle_set_per_bulb_frame(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_set_per_bulb_frame(call.data["frames"])

    async def handle_run_custom_animation(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_run_custom_animation(
                mode=call.data["mode"],
                colors=call.data.get("colors", []),
                speed=call.data.get("speed", 50),
                brightness=call.data.get("brightness", 90),
            )

    async def handle_save_scene(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_save_scene(
                name=call.data["name"],
                category=call.data.get("category", "Custom"),
                scene_data=call.data.get("scene_data"),
            )

    async def handle_update_scene(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_update_scene(
                old_name=call.data["old_name"],
                new_name=call.data.get("new_name"),
                category=call.data.get("category"),
                effect=call.data.get("effect"),
                colors=call.data.get("colors"),
                speed=call.data.get("speed"),
                brightness=call.data.get("brightness"),
                block_size=call.data.get("block_size"),
                use_current=bool(call.data.get("use_current", False)),
            )

    async def handle_delete_scene(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_delete_scene(call.data["name"])

    async def handle_save_zone_map(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_save_zone_map(call.data["zones"])

    async def handle_start_calibration(_call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_start_calibration()

    async def handle_step_calibration(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            if "tag_landmark" in call.data and call.data["tag_landmark"]:
                coord.calibration.tag_landmark(str(call.data["tag_landmark"]))
            if "delta" in call.data:
                await coord.async_step_calibration(int(call.data["delta"]))

    async def handle_commit_calibration(call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_commit_calibration(call.data.get("final_length"))

    async def handle_cancel_calibration(_call: ServiceCall) -> None:
        for coord in _get_coordinators(hass):
            await coord.async_cancel_calibration()

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_HARDWARE_SCENE,
        handle_set_hardware_scene,
        schema=vol.Schema(
            {
                vol.Optional("entity_id"): cv.entity_ids,
                vol.Optional("effect"): cv.string,
                vol.Optional("colors"): list,
                vol.Optional("speed"): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
                vol.Optional("brightness"): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
                vol.Optional("bulb_mask"): list,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_STATIC_BLOCK_PATTERN,
        handle_set_static_block_pattern,
        schema=vol.Schema(
            {
                vol.Optional("entity_id"): cv.entity_ids,
                vol.Required("colors"): list,
                vol.Optional("block_size", default=1): vol.All(vol.Coerce(int), vol.Range(min=1, max=20)),
                vol.Optional("brightness"): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
                vol.Optional("bulb_mask"): list,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_PER_BULB_FRAME,
        handle_set_per_bulb_frame,
        schema=vol.Schema(
            {
                vol.Optional("entity_id"): cv.entity_ids,
                vol.Required("frames"): [
                    vol.Schema(
                        {
                            vol.Required("index"): vol.All(vol.Coerce(int), vol.Range(min=1, max=200)),
                            vol.Required("r"): vol.All(vol.Coerce(int), vol.Range(min=0, max=255)),
                            vol.Required("g"): vol.All(vol.Coerce(int), vol.Range(min=0, max=255)),
                            vol.Required("b"): vol.All(vol.Coerce(int), vol.Range(min=0, max=255)),
                            vol.Optional("brightness", default=100): vol.All(
                                vol.Coerce(int), vol.Range(min=0, max=100)
                            ),
                        }
                    )
                ],
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_RUN_CUSTOM_ANIMATION,
        handle_run_custom_animation,
        schema=vol.Schema(
            {
                vol.Optional("entity_id"): cv.entity_ids,
                vol.Required("mode"): cv.string,
                vol.Optional("colors", default=[]): list,
                vol.Optional("speed", default=50): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
                vol.Optional("brightness", default=90): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SAVE_SCENE,
        handle_save_scene,
        schema=vol.Schema(
            {
                vol.Required("name"): cv.string,
                vol.Optional("category", default="Custom"): cv.string,
                vol.Optional("scene_data"): dict,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_SCENE,
        handle_update_scene,
        schema=vol.Schema(
            {
                vol.Required("old_name"): cv.string,
                vol.Optional("new_name"): cv.string,
                vol.Optional("category"): cv.string,
                vol.Optional("effect"): cv.string,
                vol.Optional("colors"): list,
                vol.Optional("speed"): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
                vol.Optional("brightness"): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
                vol.Optional("block_size"): vol.All(vol.Coerce(int), vol.Range(min=1, max=4)),
                vol.Optional("use_current", default=False): cv.boolean,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DELETE_SCENE,
        handle_delete_scene,
        schema=vol.Schema({vol.Required("name"): cv.string}),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SAVE_ZONE_MAP,
        handle_save_zone_map,
        schema=vol.Schema({vol.Required("zones"): dict}),
    )
    hass.services.async_register(DOMAIN, SERVICE_START_CALIBRATION, handle_start_calibration)
    hass.services.async_register(
        DOMAIN,
        SERVICE_STEP_CALIBRATION,
        handle_step_calibration,
        schema=vol.Schema(
            {
                vol.Optional("delta"): vol.Coerce(int),
                vol.Optional("tag_landmark"): cv.string,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_COMMIT_CALIBRATION,
        handle_commit_calibration,
        schema=vol.Schema(
            {
                vol.Optional("final_length"): vol.All(vol.Coerce(int), vol.Range(min=1, max=200)),
            }
        ),
    )
    hass.services.async_register(DOMAIN, SERVICE_CANCEL_CALIBRATION, handle_cancel_calibration)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Enbrighten Eternity Local from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    coordinator = EnbrightenCoordinator(hass, entry)
    await coordinator.async_initialize()
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await _async_register_frontend(hass)
    _register_services(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    coordinator: EnbrightenCoordinator | None = hass.data[DOMAIN].pop(entry.entry_id, None)
    if coordinator is not None:
        await coordinator.async_shutdown()
    return unload_ok
