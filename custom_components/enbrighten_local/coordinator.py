"""DataUpdateCoordinator, persistent Tuya v3.5 socket, and calibration manager."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .animator import CustomAnimator
from .const import (
    BUILTIN_SCENES,
    CALIBRATION_TEMP_LENGTH,
    CONF_DEVICE_ID,
    CONF_IP_ADDRESS,
    CONF_LOCAL_KEY,
    CONF_MAC_ADDRESS,
    CONF_STRAND_LENGTH,
    CONF_STRAND_LENGTH_DP,
    DEFAULT_PORT,
    DOMAIN,
    DP_BULB_MASK,
    DP_DEFAULT_STRAND_LENGTH,
    DP_POWER,
    DP_STATE,
    DP_STRAND_LENGTH_CANDIDATES,
    HARDWARE_EFFECTS,
    HEARTBEAT_INTERVAL_SECONDS,
    MAX_BLOCK_SIZE,
    MAX_BULBS,
    MIN_BLOCK_SIZE,
    MIN_BULBS,
    RECONNECT_BASE_DELAY,
    RECONNECT_MAX_DELAY,
    STATIC_PATTERN_ALTERNATING,
    STATIC_PATTERN_COLOR_BLOCKS,
    STORAGE_SCENES_KEY,
    STORAGE_VERSION,
    STORAGE_ZONES_KEY,
    TUYA_PROTOCOL_VERSION,
)
from .protocol_dp106 import (
    MODE_HARDWARE_EFFECT,
    MODE_KELVIN,
    MODE_PER_BULB,
    MODE_SCENE,
    WHITE_POINTS,
    BulbFrame,
    Dp106State,
    clamp,
    decode_dp106,
    encode_bulb_mask,
    encode_dp106,
    generate_calibration_frame,
    generate_static_block_frame,
    hex_to_rgb,
    kelvin_to_rgb,
    rgb_to_hex,
)

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class CalibrationSession:
    """Tracks state for the End-of-Strand Calibration Wizard."""

    active: bool = False
    cursor: int = 1
    previous_length: int = 50
    previous_state: Dp106State | None = None
    landmarks: dict[str, list[int]] = field(default_factory=dict)

    def step(self, delta: int) -> int:
        """Move calibration cursor by delta, clamped to [1, CALIBRATION_TEMP_LENGTH]."""
        self.cursor = clamp(self.cursor + delta, MIN_BULBS, CALIBRATION_TEMP_LENGTH)
        return self.cursor

    def tag_landmark(self, zone_name: str, index: int | None = None) -> None:
        """Tag a roof peak/corner landmark at the given or current cursor index."""
        target = clamp(index if index is not None else self.cursor, MIN_BULBS, CALIBRATION_TEMP_LENGTH)
        bucket = self.landmarks.setdefault(zone_name, [])
        if target not in bucket:
            bucket.append(target)
            bucket.sort()


class EnbrightenTuyaClient:
    """Resilient Tuya v3.5 LAN client with persistent socket and exponential backoff."""

    def __init__(
        self,
        device_id: str,
        ip_address: str,
        local_key: str,
        port: int = DEFAULT_PORT,
    ) -> None:
        """Initialize the Tuya v3.5 client."""
        self.device_id = device_id
        self.ip_address = ip_address
        self.local_key = local_key
        self.port = port
        self.protocol_version: float = TUYA_PROTOCOL_VERSION
        self._device: Any = None
        self._lock = asyncio.Lock()
        self.connected = False
        self.last_error: str | None = None
        self.last_response: dict[str, Any] | None = None

    def _create_device(self, version: float) -> Any:
        import tinytuya

        dev = tinytuya.Device(
            dev_id=self.device_id,
            address=self.ip_address,
            local_key=self.local_key,
            version=version,
        )
        dev.set_version(version)
        dev.set_socketPersistent(True)
        dev.set_socketRetryLimit(1)
        dev.set_socketTimeout(4)
        return dev

    def _ensure_device(self) -> Any:
        if self._device is None:
            self._device = self._create_device(self.protocol_version)
        return self._device

    def _check_tuya_response(
        self, action: str, res: Any, *, allow_none: bool = False
    ) -> dict[str, Any]:
        """Validate tinytuya response dict; raise RuntimeError on Error/Err."""
        if allow_none and res is None:
            self.last_response = {"status": "sent_nowait"}
            return self.last_response
        self.last_response = res if isinstance(res, dict) else {"raw": repr(res)}
        if not isinstance(res, dict) or not res:
            raise RuntimeError(f"Tuya {action} returned empty response from {self.ip_address}")
        if "Error" in res or "Err" in res:
            err_code = res.get("Err", "unknown")
            err_msg = res.get("Error", "Unknown Tuya error")
            raise RuntimeError(f"Tuya {action} error {err_code}: {err_msg} (response={res})")
        return res

    async def async_connect_and_discover(self, hass: HomeAssistant) -> dict[str, Any]:
        """Connect over TCP 6668, auto-probe Tuya version (3.5/3.4/3.3) on 914, and dump DPs."""
        async with self._lock:
            def _query() -> dict[str, Any]:
                last_err: Exception | None = None
                for ver in (self.protocol_version, 3.4, 3.3, 3.5):
                    dev = self._create_device(ver)
                    try:
                        raw = dev.status()
                        status = self._check_tuya_response(f"status(v{ver})", raw)
                        self.protocol_version = ver
                        self._device = dev
                        dps = status.get("dps", {})
                        return {"raw": status, "dps": dps if isinstance(dps, dict) else {}}
                    except Exception as err:
                        last_err = err
                        try:
                            dev.close()
                        except Exception:  # noqa: BLE001
                            pass
                        # Only probe other versions on 914 (key/version mismatch)
                        if "914" not in str(err):
                            break
                raise last_err or RuntimeError("Tuya discovery failed")

            try:
                result = await hass.async_add_executor_job(_query)
            except Exception as err:
                self.connected = False
                self.last_error = str(err)
                self.close()
                _LOGGER.error(
                    "Enbrighten %s (%s) initial discovery failed: %s",
                    self.device_id,
                    self.ip_address,
                    err,
                )
                raise

            self.connected = True
            self.last_error = None
            _LOGGER.info(
                "Enbrighten %s (%s) connected; discovered DPs: %s",
                self.device_id,
                self.ip_address,
                result.get("dps"),
            )
            return result

    async def async_set_dps(self, hass: HomeAssistant, dps: dict[int | str, Any]) -> dict[str, Any]:
        """Send a multi-DP payload over the persistent Tuya v3.5 socket (non-blocking nowait)."""
        async with self._lock:
            def _send() -> dict[str, Any]:
                dev = self._ensure_device()
                str_dps = {str(k): v for k, v in dps.items()}
                _LOGGER.debug("Sending DPs to %s (%s): %s", self.device_id, self.ip_address, str_dps)
                raw = dev.set_multiple_values(str_dps, nowait=True)
                return self._check_tuya_response("set_multiple_values", raw, allow_none=True)

            try:
                result = await hass.async_add_executor_job(_send)
            except Exception as err:
                self.connected = False
                self.last_error = str(err)
                self.close()
                _LOGGER.error(
                    "Enbrighten %s (%s) command failed for DPs %s: %s",
                    self.device_id,
                    self.ip_address,
                    dps,
                    err,
                )
                raise

            self.connected = True
            self.last_error = None
            _LOGGER.debug("Enbrighten %s response: %s", self.device_id, result)
            return result

    async def async_heartbeat(self, hass: HomeAssistant) -> dict[str, Any]:
        """Send a status poll/keepalive, retrying once on stale persistent socket."""
        async with self._lock:
            def _hb() -> dict[str, Any]:
                try:
                    dev = self._ensure_device()
                    raw = dev.status()
                    return self._check_tuya_response("heartbeat/status", raw)
                except Exception:
                    # Stale persistent TCP socket: reset and retry once before failing
                    self.close()
                    dev = self._ensure_device()
                    raw = dev.status()
                    return self._check_tuya_response("heartbeat/status", raw)

            result = await hass.async_add_executor_job(_hb)
            self.connected = True
            self.last_error = None
            return result

    def close(self) -> None:
        """Close the persistent socket if open."""
        if self._device is not None:
            try:
                self._device.close()
            except Exception:  # noqa: BLE001
                pass
            self._device = None
        self.connected = False


class EnbrightenCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator managing state, persistent socket, animator, calibration, and storage."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the Enbrighten Eternity coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.data[CONF_DEVICE_ID]}",
        )
        self.entry = entry
        self.device_id: str = entry.data[CONF_DEVICE_ID]
        self.local_key: str = entry.data[CONF_LOCAL_KEY]
        self.ip_address: str = entry.data[CONF_IP_ADDRESS]
        self.mac_address: str = entry.data.get(CONF_MAC_ADDRESS, "")
        self.strand_length_dp: int = entry.data.get(CONF_STRAND_LENGTH_DP, DP_DEFAULT_STRAND_LENGTH)

        self.client = EnbrightenTuyaClient(
            device_id=self.device_id,
            ip_address=self.ip_address,
            local_key=self.local_key,
        )
        self.animator = CustomAnimator(self._async_send_per_bulb_frames)
        self.calibration = CalibrationSession()

        self._scenes_store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_SCENES_KEY)
        self._zones_store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_ZONES_KEY)

        self.state = Dp106State()
        self.raw_dp106: str = encode_dp106(self.state)
        self.strand_length: int = clamp(entry.data.get(CONF_STRAND_LENGTH, 50), MIN_BULBS, MAX_BULBS)
        self.block_size: int = 1
        self.active_pattern: str | None = None
        self.active_scene: str | None = None
        self.discovered_dps: dict[str, Any] = {}
        self.custom_scenes: dict[str, dict[str, Any]] = {}
        self.hidden_builtin_scenes: set[str] = set()
        self.zones: dict[str, list[int]] = {}

        self._heartbeat_task: asyncio.Task[None] | None = None
        self._stop_event = asyncio.Event()

    async def async_initialize(self) -> None:
        """Load persisted scenes/zones, discover datapoints, and start heartbeat loop."""
        scenes_data = await self._scenes_store.async_load()
        if isinstance(scenes_data, dict):
            if "scenes" in scenes_data and isinstance(scenes_data["scenes"], dict):
                self.custom_scenes = scenes_data["scenes"]
                self.hidden_builtin_scenes = set(scenes_data.get("hidden", []))
            else:
                self.custom_scenes = scenes_data

        zones_data = await self._zones_store.async_load()
        if isinstance(zones_data, dict):
            self.zones = zones_data

        await self._async_discover_initial_dps()
        self._heartbeat_task = asyncio.create_task(
            self._async_connection_loop(),
            name=f"{DOMAIN}_heartbeat_{self.device_id}",
        )
        self._publish_state()

    async def async_shutdown(self) -> None:
        """Stop animator, heartbeat loop, and close socket."""
        self._stop_event.set()
        await self.animator.stop()
        if self._heartbeat_task is not None:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
            self._heartbeat_task = None
        self.client.close()

    async def _async_discover_initial_dps(self) -> None:
        """Dump active datapoints 1..255 on initial connection and detect strand length DP."""
        try:
            res = await self.client.async_connect_and_discover(self.hass)
            dps = res.get("dps", {})
            if isinstance(dps, dict):
                self.discovered_dps = {str(k): v for k, v in dps.items() if 1 <= int(k) <= 255}
                for candidate in DP_STRAND_LENGTH_CANDIDATES:
                    val = self.discovered_dps.get(str(candidate))
                    if isinstance(val, int) and MIN_BULBS <= val <= MAX_BULBS:
                        self.strand_length_dp = candidate
                        self.strand_length = val
                        break
                if str(DP_STATE) in self.discovered_dps and isinstance(self.discovered_dps[str(DP_STATE)], str):
                    self.raw_dp106 = self.discovered_dps[str(DP_STATE)]
                    try:
                        self.state = decode_dp106(self.raw_dp106)
                    except ValueError:
                        pass
        except Exception as err:  # noqa: BLE001
            self.client.connected = False
            self.client.last_error = str(err)
            _LOGGER.warning("Initial DP discovery failed for %s (%s): %s", self.device_id, self.ip_address, err)

    async def _async_connection_loop(self) -> None:
        """Maintain persistent TCP 6668 socket with exponential backoff and heartbeats."""
        backoff = RECONNECT_BASE_DELAY
        while not self._stop_event.is_set():
            was_connected = self.client.connected
            prev_dp106 = self.raw_dp106
            prev_power = self.state.power
            try:
                status = await self.client.async_heartbeat(self.hass)
                dps = status.get("dps", {}) if isinstance(status, dict) else {}
                if isinstance(dps, dict) and dps:
                    self.discovered_dps.update({str(k): v for k, v in dps.items()})
                    if str(DP_POWER) in dps and isinstance(dps[str(DP_POWER)], bool):
                        self.state.power = dps[str(DP_POWER)]
                    if str(DP_STATE) in dps and isinstance(dps[str(DP_STATE)], str):
                        self.raw_dp106 = dps[str(DP_STATE)]
                backoff = RECONNECT_BASE_DELAY
                if (
                    was_connected != self.client.connected
                    or prev_dp106 != self.raw_dp106
                    or prev_power != self.state.power
                ):
                    self._publish_state()
                await asyncio.sleep(HEARTBEAT_INTERVAL_SECONDS)
            except asyncio.CancelledError:
                break
            except Exception as err:  # noqa: BLE001
                self.client.connected = False
                self.client.last_error = str(err)
                self.client.close()
                if was_connected:
                    self._publish_state()
                _LOGGER.debug("Socket heartbeat error (%s); reconnecting in %.1fs", err, backoff)
                await asyncio.sleep(backoff)
                backoff = min(RECONNECT_MAX_DELAY, backoff * 2)

    def _publish_state(self) -> None:
        """Push updated snapshot to all HA entities."""
        self.async_set_updated_data(self.build_snapshot())

    def build_snapshot(self) -> dict[str, Any]:
        """Build a serializable snapshot for entities and the Lovelace studio card."""
        return {
            "power": self.state.power,
            "brightness": self.state.brightness,
            "speed": self.state.speed,
            "effect": self.active_pattern or self.state.effect_name,
            "kelvin": self.state.kelvin,
            "colors": [rgb_to_hex(c) for c in self.state.colors],
            "strand_length": self.strand_length,
            "strand_length_dp": self.strand_length_dp,
            "block_size": self.block_size,
            "active_scene": self.active_scene,
            "raw_dp106": self.raw_dp106,
            "connected": self.client.connected,
            "protocol_version": self.client.protocol_version,
            "last_error": self.client.last_error,
            "last_response": self.client.last_response,
            "discovered_dps": self.discovered_dps,
            "zones": self.zones,
            "scenes": self.all_scenes,
            "calibration": {
                "active": self.calibration.active,
                "cursor": self.calibration.cursor,
                "landmarks": self.calibration.landmarks,
            },
        }

    @property
    def all_scenes(self) -> dict[str, dict[str, Any]]:
        """Return merged built-in (excluding deleted/renamed) and user-saved scenes."""
        merged = {
            k: v for k, v in BUILTIN_SCENES.items() if k not in self.hidden_builtin_scenes
        }
        merged.update(self.custom_scenes)
        return merged

    async def _async_push_state(self, extra_dps: dict[int, Any] | None = None) -> None:
        """Encode dp106, update HA state optimistically, and push to controller."""
        self.raw_dp106 = encode_dp106(self.state)
        self._publish_state()
        payload: dict[int | str, Any] = {
            DP_POWER: self.state.power,
            DP_STATE: self.raw_dp106,
        }
        if self.state.bulb_mask is not None:
            payload[DP_BULB_MASK] = encode_bulb_mask(self.state.bulb_mask, self.strand_length)
        if extra_dps:
            payload.update(extra_dps)
        try:
            await self.client.async_set_dps(self.hass, payload)
        except Exception as err:  # noqa: BLE001
            self.client.connected = False
            self.client.last_error = str(err)
            _LOGGER.warning("Failed pushing DP payload to %s: %s", self.device_id, err)
            self._publish_state()

    async def _async_send_per_bulb_frames(self, frames: list[BulbFrame]) -> None:
        """Callback used by CustomAnimator to stream per-bulb dp106 frames."""
        self.state.power = True
        self.state.mode = MODE_PER_BULB
        self.state.per_bulb_frames = frames
        await self._async_push_state()

    async def async_set_power(self, turn_on: bool) -> None:
        """Turn the light strip on or off."""
        if not turn_on:
            await self.animator.stop()
        self.state.power = turn_on
        try:
            await self.client.async_set_dps(self.hass, {DP_POWER: turn_on})
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Power DP %s failed on %s: %s", DP_POWER, self.device_id, err)
        self._publish_state()

    async def async_set_brightness(self, brightness_pct: int) -> None:
        """Set global brightness (1..100%)."""
        self.state.brightness = clamp(brightness_pct, 1, 100)
        self.state.power = True
        await self._async_push_state()

    async def async_set_speed(self, speed_pct: int) -> None:
        """Set animation speed (0..100%). 0% freezes all motion."""
        self.state.speed = clamp(speed_pct, 0, 100)
        if self.state.speed == 0 and self.animator.is_running:
            await self.animator.freeze()
        await self._async_push_state()

    async def async_set_kelvin(self, kelvin: int) -> None:
        """Set white color temperature (2200K..6000K) without resetting active effect or speed."""
        await self.animator.stop()
        k = clamp(kelvin, 2200, 6000)
        self.active_scene = None
        self.state.power = True
        self.state.mode = MODE_KELVIN
        self.state.kelvin = k
        self.state.wrgb_colors = None
        self.state.scene_id = None
        self.state.colors = [kelvin_to_rgb(k)]
        self.state.per_bulb_frames = None
        await self._async_push_state()

    async def async_set_hardware_scene(
        self,
        effect: str | None = None,
        colors: list[str] | list[tuple[int, int, int]] | None = None,
        speed: int | None = None,
        brightness: int | None = None,
        bulb_mask: list[int] | None = None,
    ) -> None:
        """Update effect, colors, speed, brightness, or bulb_mask independently without clobbering others."""
        await self.animator.stop()

        # If only changing colors while a static block pattern is active, preserve the pattern & block size
        if effect is None and colors is not None and self.active_pattern:
            await self.async_set_static_block_pattern(
                colors=colors,
                block_size=self.block_size,
                brightness=brightness,
                bulb_mask=bulb_mask if bulb_mask is not None else self.state.bulb_mask,
            )
            return

        self.active_scene = None
        self.state.power = True
        self.state.mode = MODE_HARDWARE_EFFECT
        self.state.scene_id = None
        self.state.per_bulb_frames = None

        if effect is not None:
            self.active_pattern = None
            self.state.effect_id = HARDWARE_EFFECTS.get(effect, self.state.effect_id)

        if colors is not None and colors:
            parsed_colors: list[tuple[int, int, int]] = [
                hex_to_rgb(c) if isinstance(c, str) else c for c in colors[:6]
            ]
            self.state.kelvin = None
            self.state.wrgb_colors = None
            self.state.colors = parsed_colors

        if speed is not None:
            self.state.speed = clamp(speed, 0, 100)
        if brightness is not None:
            self.state.brightness = clamp(brightness, 1, 100)
        if bulb_mask is not None:
            self.state.bulb_mask = bulb_mask

        await self._async_push_state()

    async def async_set_static_block_pattern(
        self,
        colors: list[str] | list[tuple[int, int, int]],
        block_size: int = 1,
        brightness: int | None = None,
        bulb_mask: list[int] | None = None,
    ) -> None:
        """Push a static 1, 2, 3, or 4 puck block pattern via dp106 color-slot duplication or Blocking."""
        await self.animator.stop()
        parsed_colors = [hex_to_rgb(c) if isinstance(c, str) else c for c in colors[:6]]
        self.block_size = clamp(block_size, 1, 4)
        self.active_pattern = (
            STATIC_PATTERN_ALTERNATING if self.block_size == 1 else STATIC_PATTERN_COLOR_BLOCKS
        )
        bright = clamp(brightness if brightness is not None else self.state.brightness, 1, 100)

        frames = generate_static_block_frame(
            colors=parsed_colors,
            block_size=self.block_size,
            strand_length=self.strand_length,
            brightness=bright,
            bulb_mask=bulb_mask,
        )

        if self.block_size == 2:
            effect_name = "Solid"
            wire_rgb = [c for c in parsed_colors[:3] for _ in range(2)]
        elif self.block_size == 3:
            effect_name = "Solid"
            wire_rgb = [c for c in parsed_colors[:2] for _ in range(3)]
        elif self.block_size == 4:
            effect_name = "Blocking"
            wire_rgb = parsed_colors[:6]
        else:
            effect_name = "Solid"
            wire_rgb = parsed_colors[:6]

        self.state.power = True
        self.state.mode = MODE_PER_BULB
        self.state.effect_id = HARDWARE_EFFECTS[effect_name]
        self.state.speed = 0
        self.state.brightness = bright
        self.state.kelvin = None
        self.state.wrgb_colors = [
            WHITE_POINTS[3000] if (r >= 250 and g >= 250 and b >= 250) else (0, r, g, b)
            for r, g, b in wire_rgb
        ]
        self.state.scene_id = None
        self.state.colors = parsed_colors
        self.state.bulb_mask = bulb_mask
        self.state.per_bulb_frames = frames
        await self._async_push_state()

    async def async_set_per_bulb_frame(self, frames_data: list[dict[str, Any]]) -> None:
        """Set exact {index, r, g, b, brightness} values for individual pucks."""
        await self.animator.stop()
        frames = [
            BulbFrame(
                index=int(item["index"]),
                r=int(item["r"]),
                g=int(item["g"]),
                b=int(item["b"]),
                brightness=int(item.get("brightness", 100)),
            )
            for item in frames_data
        ]
        self.active_pattern = None
        self.state.power = True
        self.state.mode = MODE_PER_BULB
        self.state.speed = 0
        self.state.per_bulb_frames = frames
        await self._async_push_state()

    async def async_run_custom_animation(
        self,
        mode: str,
        colors: list[str],
        speed: int,
        brightness: int,
    ) -> None:
        """Start host-driven custom animation loop."""
        parsed_colors = [hex_to_rgb(c) for c in colors[:6]] if colors else list(self.state.colors)
        self.state.colors = parsed_colors
        self.state.speed = clamp(speed, 0, 100)
        self.state.brightness = clamp(brightness, 1, 100)
        self.active_pattern = None
        await self.animator.start(
            mode=mode,
            colors=parsed_colors,
            speed=self.state.speed,
            brightness=self.state.brightness,
            strand_length=self.strand_length,
            zones=self.zones,
        )

    async def async_set_strand_length(self, length: int) -> None:
        """Sync active bulb count (1..200) directly with controller flash memory."""
        self.strand_length = clamp(length, MIN_BULBS, MAX_BULBS)
        await self._async_push_state(extra_dps={self.strand_length_dp: self.strand_length})

    async def async_apply_scene(self, scene_name: str) -> None:
        """Apply a built-in or saved custom scene by name."""
        scene = self.all_scenes.get(scene_name)
        if not scene:
            raise ValueError(f"Unknown scene: {scene_name}")
        self.active_scene = scene_name
        mode = scene.get("mode", "hardware")
        colors = scene.get("colors", ["#FFFFFF"])
        speed = int(scene.get("speed", 0))
        brightness = int(scene.get("brightness", 90))
        block_size = int(scene.get("block_size", 1))
        kelvin = scene.get("kelvin")

        if mode == "kelvin" and kelvin:
            await self.async_set_kelvin(int(kelvin))
            await self.async_set_brightness(brightness)
        elif mode == "pattern":
            await self.async_set_static_block_pattern(
                colors=colors,
                block_size=block_size,
                brightness=brightness,
            )
        elif mode == "zone":
            zone_names = scene.get("zones", [])
            mask: list[int] = []
            for z in zone_names:
                mask.extend(self.zones.get(z, []))
            await self.async_set_hardware_scene(
                effect=scene.get("effect", "Solid"),
                colors=colors,
                speed=speed,
                brightness=brightness,
                bulb_mask=sorted(set(mask)) if mask else None,
            )
        else:
            await self.async_set_hardware_scene(
                effect=scene.get("effect", "Solid"),
                colors=colors,
                speed=speed,
                brightness=brightness,
            )
        self.active_scene = scene_name
        self._publish_state()

    async def _async_persist_scenes(self) -> None:
        """Save custom scenes and hidden built-in scene list to HA storage."""
        await self._scenes_store.async_save(
            {
                "scenes": self.custom_scenes,
                "hidden": sorted(self.hidden_builtin_scenes),
            }
        )

    async def async_save_scene(
        self,
        name: str,
        category: str = "Custom",
        scene_data: dict[str, Any] | None = None,
    ) -> None:
        """Save a scene snapshot to .storage/enbrighten_local_scenes.json."""
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Scene name cannot be empty")
        snapshot = dict(scene_data) if scene_data else {
            "name": clean_name,
            "category": category or "Custom",
            "mode": "pattern" if self.active_pattern else ("kelvin" if self.state.kelvin else "hardware"),
            "effect": self.active_pattern or self.state.effect_name,
            "colors": [rgb_to_hex(c) for c in self.state.colors],
            "speed": self.state.speed,
            "brightness": self.state.brightness,
            "block_size": self.block_size,
            "kelvin": self.state.kelvin,
            "bulb_overrides": [],
        }
        snapshot["name"] = clean_name
        snapshot.setdefault("category", category or "Custom")
        self.hidden_builtin_scenes.discard(clean_name)
        self.custom_scenes[clean_name] = snapshot
        self.active_scene = clean_name
        await self._async_persist_scenes()
        self._publish_state()

    async def async_update_scene(
        self,
        old_name: str,
        new_name: str | None = None,
        category: str | None = None,
        effect: str | None = None,
        colors: list[str] | None = None,
        speed: int | None = None,
        brightness: int | None = None,
        block_size: int | None = None,
        use_current: bool = False,
    ) -> None:
        """Edit, rename, or recategorize an existing built-in or custom scene."""
        existing = self.all_scenes.get(old_name)
        if not existing:
            raise ValueError(f"Scene not found: {old_name}")
        target_name = (new_name or old_name).strip()
        if not target_name:
            raise ValueError("Scene name cannot be empty")

        updated = dict(existing)
        if use_current:
            updated.update(
                {
                    "mode": "pattern" if self.active_pattern else ("kelvin" if self.state.kelvin else "hardware"),
                    "effect": self.active_pattern or self.state.effect_name,
                    "colors": [rgb_to_hex(c) for c in self.state.colors],
                    "speed": self.state.speed,
                    "brightness": self.state.brightness,
                    "block_size": self.block_size,
                    "kelvin": self.state.kelvin,
                }
            )
        updated["name"] = target_name
        if category is not None:
            updated["category"] = category
        if effect is not None:
            updated["effect"] = effect
            if effect in (STATIC_PATTERN_ALTERNATING, STATIC_PATTERN_COLOR_BLOCKS):
                updated["mode"] = "pattern"
                updated["kelvin"] = None
            else:
                updated["mode"] = "hardware"
                updated["kelvin"] = None
        if colors is not None and colors:
            updated["colors"] = colors[:6]
        if speed is not None:
            updated["speed"] = clamp(speed, 0, 100)
        if brightness is not None:
            updated["brightness"] = clamp(brightness, 1, 100)
        if block_size is not None:
            updated["block_size"] = clamp(block_size, 1, 4)

        if target_name != old_name:
            self.custom_scenes.pop(old_name, None)
            if old_name in BUILTIN_SCENES:
                self.hidden_builtin_scenes.add(old_name)
            if self.active_scene == old_name:
                self.active_scene = target_name

        self.hidden_builtin_scenes.discard(target_name)
        self.custom_scenes[target_name] = updated
        await self._async_persist_scenes()
        self._publish_state()

    async def async_delete_scene(self, name: str) -> None:
        """Delete a custom scene or hide a built-in scene persistently."""
        self.custom_scenes.pop(name, None)
        if name in BUILTIN_SCENES:
            self.hidden_builtin_scenes.add(name)
        if self.active_scene == name:
            self.active_scene = None
        await self._async_persist_scenes()
        self._publish_state()

    async def async_save_zone_map(self, zones: dict[str, list[int]]) -> None:
        """Persist named roofline segments to .storage/enbrighten_local_zones.json."""
        self.zones = {k: sorted(set(int(i) for i in v)) for k, v in zones.items()}
        await self._zones_store.async_save(self.zones)
        self._publish_state()

    # --- End-of-Strand Calibration Wizard ---

    async def async_start_calibration(self) -> None:
        """Begin strand calibration: set length to 150, cursor to current length."""
        await self.animator.stop()
        self.calibration = CalibrationSession(
            active=True,
            cursor=clamp(self.strand_length, MIN_BULBS, CALIBRATION_TEMP_LENGTH),
            previous_length=self.strand_length,
            previous_state=self.state,
        )
        frames = generate_calibration_frame(self.calibration.cursor, CALIBRATION_TEMP_LENGTH)
        self.state = Dp106State(
            power=True,
            mode=MODE_PER_BULB,
            effect_id=HARDWARE_EFFECTS["Solid"],
            brightness=100,
            speed=0,
            per_bulb_frames=frames,
        )
        await self._async_push_state(extra_dps={self.strand_length_dp: CALIBRATION_TEMP_LENGTH})

    async def async_step_calibration(self, delta: int) -> None:
        """Step the green calibration marker by delta (-10, -1, +1, +10)."""
        if not self.calibration.active:
            await self.async_start_calibration()
            return
        cursor = self.calibration.step(delta)
        frames = generate_calibration_frame(cursor, CALIBRATION_TEMP_LENGTH)
        self.state.per_bulb_frames = frames
        await self._async_push_state()

    async def async_commit_calibration(self, final_length: int | None = None) -> None:
        """Lock calibrated strand length into flash memory and save landmarks."""
        target_length = clamp(
            final_length if final_length is not None else self.calibration.cursor,
            MIN_BULBS,
            MAX_BULBS,
        )
        if self.calibration.landmarks:
            merged = dict(self.zones)
            merged.update(self.calibration.landmarks)
            await self.async_save_zone_map(merged)

        prev = self.calibration.previous_state or Dp106State()
        self.calibration = CalibrationSession(active=False)
        self.state = prev
        self.strand_length = target_length
        await self._async_push_state(extra_dps={self.strand_length_dp: target_length})

    async def async_cancel_calibration(self) -> None:
        """Cancel calibration and restore previous strand length and lighting state."""
        prev_len = self.calibration.previous_length
        prev_state = self.calibration.previous_state or Dp106State()
        self.calibration = CalibrationSession(active=False)
        self.state = prev_state
        self.strand_length = prev_len
        await self._async_push_state(extra_dps={self.strand_length_dp: prev_len})
