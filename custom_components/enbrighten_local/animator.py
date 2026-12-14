"""Host-driven custom animation engine for Enbrighten Eternity Lights."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
import logging
import math

from .const import KELVIN_MAX, KELVIN_MIN
from .protocol_dp106 import BulbFrame, clamp, kelvin_to_rgb

_LOGGER = logging.getLogger(__name__)

SendFramesCallback = Callable[[list[BulbFrame]], Awaitable[None]]


def compute_fps(speed: int) -> float:
    """Map speed (1..100%) to host animation frame rate (1.0..15.0 FPS)."""
    if speed <= 0:
        return 0.0
    return round(1.0 + (clamp(speed, 1, 100) / 100.0) * 14.0, 2)


def interpolate_palette(
    colors: list[tuple[int, int, int]],
    t: float,
) -> tuple[int, int, int]:
    """Linearly interpolate a cyclic RGB palette at normalized position t in [0, 1)."""
    if not colors:
        return (255, 255, 255)
    if len(colors) == 1:
        return colors[0]
    n = len(colors)
    pos = (t % 1.0) * n
    idx0 = int(pos) % n
    idx1 = (idx0 + 1) % n
    frac = pos - int(pos)
    c0, c1 = colors[idx0], colors[idx1]
    return (
        round(c0[0] + (c1[0] - c0[0]) * frac),
        round(c0[1] + (c1[1] - c0[1]) * frac),
        round(c0[2] + (c1[2] - c0[2]) * frac),
    )


def render_animation_frame(
    mode: str,
    step: int,
    strand_length: int,
    colors: list[tuple[int, int, int]],
    brightness: int,
    zones: dict[str, list[int]] | None = None,
) -> list[BulbFrame]:
    """Render a single animation frame for the given custom animation mode."""
    length = max(1, strand_length)
    bright = clamp(brightness, 1, 100)
    palette = colors or [(255, 255, 255)]
    frames: list[BulbFrame] = []

    if mode == "circadian_kelvin":
        # Smooth sinusoidal oscillation between 2200K and 6000K
        phase = (math.sin(step * 0.08) + 1.0) / 2.0
        kelvin = round(KELVIN_MIN + phase * (KELVIN_MAX - KELVIN_MIN))
        r, g, b = kelvin_to_rgb(kelvin)
        for idx in range(1, length + 1):
            frames.append(BulbFrame(index=idx, r=r, g=g, b=b, brightness=bright))
        return frames

    if mode == "zone_chase" and zones:
        zone_names = list(zones.keys())
        active_zone = zone_names[step % len(zone_names)] if zone_names else None
        active_set = set(zones.get(active_zone, [])) if active_zone else set()
        color = palette[step % len(palette)]
        for idx in range(1, length + 1):
            if idx in active_set:
                frames.append(BulbFrame(index=idx, r=color[0], g=color[1], b=color[2], brightness=bright))
            else:
                frames.append(BulbFrame(index=idx, r=color[0], g=color[1], b=color[2], brightness=max(5, bright // 6)))
        return frames

    # Default: gradient_flow (smooth moving gradient across the strand)
    offset = (step * 0.03) % 1.0
    for idx in range(1, length + 1):
        t = ((idx - 1) / float(length) + offset) % 1.0
        r, g, b = interpolate_palette(palette, t)
        frames.append(BulbFrame(index=idx, r=r, g=g, b=b, brightness=bright))
    return frames


class CustomAnimator:
    """Manages an async host-driven animation loop streaming dp106 frames."""

    def __init__(self, send_frames: SendFramesCallback) -> None:
        """Initialize the animator."""
        self._send_frames = send_frames
        self._task: asyncio.Task[None] | None = None
        self._running = False
        self._mode = "gradient_flow"
        self._colors: list[tuple[int, int, int]] = [(255, 255, 255)]
        self._speed = 50
        self._brightness = 100
        self._strand_length = 50
        self._zones: dict[str, list[int]] = {}
        self._step = 0

    @property
    def is_running(self) -> bool:
        """Return True if an animation loop is currently active."""
        return self._running

    async def start(
        self,
        mode: str,
        colors: list[tuple[int, int, int]],
        speed: int,
        brightness: int,
        strand_length: int,
        zones: dict[str, list[int]] | None = None,
    ) -> None:
        """Start or update the custom animation loop (freezes on current frame if speed == 0)."""
        await self.stop()
        self._mode = mode
        self._colors = colors or [(255, 255, 255)]
        self._speed = clamp(speed, 0, 100)
        self._brightness = clamp(brightness, 1, 100)
        self._strand_length = max(1, strand_length)
        self._zones = zones or {}

        # Always push the current frame immediately
        frame = render_animation_frame(
            mode=self._mode,
            step=self._step,
            strand_length=self._strand_length,
            colors=self._colors,
            brightness=self._brightness,
            zones=self._zones,
        )
        await self._send_frames(frame)

        if self._speed == 0:
            self._running = False
            return

        self._running = True
        self._task = asyncio.create_task(self._loop(), name="enbrighten_custom_animator")

    async def freeze(self) -> None:
        """Freeze the animation on its current frame."""
        self._speed = 0
        await self.stop()

    async def stop(self) -> None:
        """Stop any running animation task."""
        self._running = False
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _loop(self) -> None:
        """Stream frames at 1..15 FPS until stopped."""
        try:
            while self._running and self._speed > 0:
                fps = compute_fps(self._speed)
                interval = 1.0 / max(1.0, fps)
                await asyncio.sleep(interval)
                self._step += 1
                frame = render_animation_frame(
                    mode=self._mode,
                    step=self._step,
                    strand_length=self._strand_length,
                    colors=self._colors,
                    brightness=self._brightness,
                    zones=self._zones,
                )
                await self._send_frames(frame)
        except asyncio.CancelledError:
            pass
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Custom animator stopped due to error: %s", err)
            self._running = False
