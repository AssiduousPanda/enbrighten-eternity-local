"""Pure-Python dp106 hex codec and frame generator for Enbrighten Eternity Lights.

Hardware dp106 layout:
    B0 mode  B1 effect  B2B3 speed(0..1000)  B4B5 brightness(1..1000)
    then (ncolors - 1) digit, '#', then each color as 8 hex = WWRRGGBB.
    B0 = 0xff -> color/effect mode (1..6 colors follow)
    B0 = 0x00 -> factory-fresh color/effect state
    B0 = other -> built-in scene ID (no color list) or DIY scene
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Iterable

from .const import (
    CALIBRATION_TEMP_LENGTH,
    HARDWARE_EFFECT_BY_ID,
    HARDWARE_EFFECTS,
    KELVIN_MAX,
    KELVIN_MIN,
    MAX_BLOCK_SIZE,
    MAX_BULBS,
    MAX_COLORS,
    MIN_BLOCK_SIZE,
    MIN_BULBS,
)

MODE_COLOR = 0xFF
MODE_HARDWARE_EFFECT = 0xFF
MODE_KELVIN = 0xFF
MODE_PER_BULB = 0xFF
MODE_SCENE = 0x01

# Exact Enbrighten app white presets: kelvin -> (W, R, G, B)
WHITE_POINTS: dict[int, tuple[int, int, int, int]] = {
    2200: (0xFF, 0x00, 0x00, 0x00),
    2700: (0x94, 0x00, 0x4A, 0x20),
    3000: (0x6B, 0x20, 0x65, 0x2B),
    4000: (0x42, 0x14, 0x70, 0x36),
    5000: (0x31, 0x1E, 0x7D, 0x44),
    6000: (0x21, 0x30, 0x80, 0x48),
}


@dataclass(slots=True)
class BulbFrame:
    """Single puck color and brightness state (1-based index)."""

    index: int
    r: int
    g: int
    b: int
    brightness: int = 100
    w: int = 0

    def to_hex(self) -> str:
        """Encode puck as 8-char WWRRGGBB hex scaled by brightness."""
        scale = max(0, min(100, int(self.brightness))) / 100.0
        r = max(0, min(255, round(self.r * scale)))
        g = max(0, min(255, round(self.g * scale)))
        b = max(0, min(255, round(self.b * scale)))
        w = max(0, min(255, round(self.w * scale)))
        return f"{w:02x}{r:02x}{g:02x}{b:02x}"


@dataclass(slots=True)
class Dp106State:
    """Decoded representation of the Enbrighten Eternity dp106 payload."""

    power: bool = True
    mode: int = MODE_COLOR
    effect_id: int = HARDWARE_EFFECTS["Solid"]
    brightness: int = 100  # 1..100 %
    speed: int = 0  # 0..100 % (0 freezes motion)
    direction: int = 0  # 0 = forward, 1 = reverse (dp101)
    kelvin: int | None = None
    colors: list[tuple[int, int, int]] = field(default_factory=lambda: [(255, 255, 255)])
    wrgb_colors: list[tuple[int, int, int, int]] | None = None
    scene_id: int | None = None
    bulb_mask: list[int] | None = None
    per_bulb_frames: list[BulbFrame] | None = None

    @property
    def effect_name(self) -> str:
        """Return the human-readable effect name."""
        return HARDWARE_EFFECT_BY_ID.get(self.effect_id, "Solid")


def clamp(value: int, low: int, high: int) -> int:
    """Clamp integer value to [low, high]."""
    return max(low, min(high, int(value)))


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Parse '#RRGGBB' or 'RRGGBB' into an (r, g, b) tuple."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return (
        int(cleaned[0:2], 16),
        int(cleaned[2:4], 16),
        int(cleaned[4:6], 16),
    )


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    """Format an (r, g, b) tuple as '#RRGGBB'."""
    r, g, b = (clamp(c, 0, 255) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def kelvin_to_wrgb(kelvin: int) -> tuple[int, int, int, int]:
    """Interpolate Enbrighten's hardware WHITE_POINTS (2200K..6000K) to (W, R, G, B)."""
    k = clamp(kelvin, KELVIN_MIN, KELVIN_MAX)
    points = sorted(WHITE_POINTS)
    if k in WHITE_POINTS:
        return WHITE_POINTS[k]
    hi = next((p for p in points if p >= k), points[-1])
    lo = next((p for p in reversed(points) if p <= k), points[0])
    if hi == lo:
        return WHITE_POINTS[lo]
    t = (k - lo) / float(hi - lo)
    a = WHITE_POINTS[lo]
    b = WHITE_POINTS[hi]
    return (
        round(a[0] + (b[0] - a[0]) * t),
        round(a[1] + (b[1] - a[1]) * t),
        round(a[2] + (b[2] - a[2]) * t),
        round(a[3] + (b[3] - a[3]) * t),
    )


def kelvin_to_rgb(kelvin: int) -> tuple[int, int, int]:
    """Convert Kelvin (2200K..6000K) to an approximate RGB color for HA/UI display."""
    k = clamp(kelvin, KELVIN_MIN, KELVIN_MAX) / 100.0
    if k <= 66:
        r = 255.0
        g = 99.4708025861 * math.log(k) - 161.1195681661
        b = 0.0 if k <= 19 else 138.5177312231 * math.log(k - 10.0) - 305.0447927307
    else:
        r = 329.698727446 * ((k - 60.0) ** -0.1332047592)
        g = 288.1221695283 * ((k - 60.0) ** -0.0755148492)
        b = 255.0
    return (clamp(round(r), 0, 255), clamp(round(g), 0, 255), clamp(round(b), 0, 255))


def encode_bulb_mask(active_indices: Iterable[int], strand_length: int) -> str:
    """Encode 1-based active bulb indices as Enbrighten dp104 '1'/'0' mask string."""
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    active = set(active_indices)
    return "".join("1" if idx in active else "0" for idx in range(1, length + 1))


def decode_bulb_mask(mask_str: str, strand_length: int) -> list[int]:
    """Decode a dp104 '1'/'0' mask string into sorted 1-based active bulb indices."""
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    if not mask_str:
        return []
    if set(mask_str) <= {"0", "1"}:
        return [idx for idx, ch in enumerate(mask_str[:length], start=1) if ch == "1"]
    # Fallback hex bitmask decode
    raw = bytes.fromhex(mask_str)
    indices: list[int] = []
    for byte_idx, byte_val in enumerate(raw):
        for bit in range(8):
            bulb = byte_idx * 8 + bit + 1
            if bulb > length:
                break
            if byte_val & (1 << bit):
                indices.append(bulb)
    return indices


def encode_dp106(state: Dp106State) -> str:
    """Serialize a Dp106State into the exact Enbrighten Eternity dp106 hex string."""
    speed_1000 = clamp(round(clamp(state.speed, 0, 100) * 10), 0, 1000)
    brightness_1000 = clamp(round(clamp(state.brightness, 1, 100) * 10), 1, 1000)

    if state.scene_id is not None:
        b0 = clamp(state.scene_id, 1, 254)
        b1 = clamp(state.effect_id, 0, 255)
        return f"{b0:02x}{b1:02x}{speed_1000:04x}{brightness_1000:04x}"

    b0 = MODE_COLOR
    b1 = clamp(state.effect_id, 0, 255)

    wrgb_list: list[tuple[int, int, int, int]] = []
    if state.wrgb_colors:
        wrgb_list = list(state.wrgb_colors[:MAX_COLORS])
    elif state.kelvin is not None:
        wrgb_list = [kelvin_to_wrgb(state.kelvin)]
    elif state.colors:
        wrgb_list = []
        for r, g, b in state.colors[:MAX_COLORS]:
            cr, cg, cb = clamp(r, 0, 255), clamp(g, 0, 255), clamp(b, 0, 255)
            # Use dedicated W diode for pure white (#FFFFFF) instead of washed-out RGB white
            if cr >= 250 and cg >= 250 and cb >= 250:
                wrgb_list.append(WHITE_POINTS[3000])
            else:
                wrgb_list.append((0, cr, cg, cb))
    else:
        wrgb_list = [(255, 0, 0, 0)]

    header = f"{b0:02x}{b1:02x}{speed_1000:04x}{brightness_1000:04x}{len(wrgb_list) - 1}"
    color_parts = [f"{w:02x}{r:02x}{g:02x}{b:02x}" for w, r, g, b in wrgb_list]
    return header + "#" + "#".join(color_parts)


def decode_dp106(payload: str) -> Dp106State:
    """Deserialize an Enbrighten Eternity dp106 hex string into a Dp106State."""
    if not payload or not isinstance(payload, str):
        raise ValueError("dp106 payload must be a non-empty string")

    parts = payload.strip().split("#")
    header = parts[0]
    if len(header) < 11:
        raise ValueError(f"Unrecognized dp106 header format: {header!r}")

    b0 = int(header[0:2], 16)
    b1 = int(header[2:4], 16)
    if len(header) == 11:
        speed_1000 = int(header[4:6], 16)
        brightness_1000 = int(header[6:10], 16)
    else:
        speed_1000 = int(header[4:8], 16)
        brightness_1000 = int(header[8:12], 16)

    speed = clamp(round(speed_1000 / 10.0), 0, 100)
    brightness = clamp(round(brightness_1000 / 10.0), 1, 100)

    body = "".join(parts[1:])
    wrgb_colors: list[tuple[int, int, int, int]] = []
    rgb_colors: list[tuple[int, int, int]] = []
    for i in range(0, len(body) - 7, 8):
        chunk = body[i : i + 8]
        w = int(chunk[0:2], 16)
        r = int(chunk[2:4], 16)
        g = int(chunk[4:6], 16)
        b = int(chunk[6:8], 16)
        wrgb_colors.append((w, r, g, b))
        rgb_colors.append((r, g, b) if (r or g or b) else (255, 220, 180))

    if b0 in (MODE_COLOR, 0x00):
        return Dp106State(
            power=True,
            mode=MODE_COLOR,
            effect_id=b1,
            brightness=brightness,
            speed=speed,
            colors=rgb_colors or [(255, 255, 255)],
            wrgb_colors=wrgb_colors or None,
        )

    return Dp106State(
        power=True,
        mode=MODE_SCENE,
        effect_id=b1,
        scene_id=b0,
        brightness=brightness,
        speed=speed,
        colors=rgb_colors or [(255, 255, 255)],
        wrgb_colors=wrgb_colors or None,
    )


def generate_static_block_frame(
    colors: list[tuple[int, int, int]],
    block_size: int,
    strand_length: int,
    brightness: int = 100,
    bulb_mask: list[int] | None = None,
) -> list[BulbFrame]:
    """Generate a static per-bulb frame alternating palette colors every N pucks."""
    if not colors:
        raise ValueError("At least one RGB color is required")
    n_pucks = clamp(block_size, MIN_BLOCK_SIZE, MAX_BLOCK_SIZE)
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    bright = clamp(brightness, 0, 100)
    mask_set = set(bulb_mask) if bulb_mask is not None else None

    frames: list[BulbFrame] = []
    for idx in range(1, length + 1):
        if mask_set is not None and idx not in mask_set:
            frames.append(BulbFrame(index=idx, r=0, g=0, b=0, brightness=0))
            continue
        color_idx = ((idx - 1) // n_pucks) % len(colors)
        r, g, b = colors[color_idx]
        frames.append(BulbFrame(index=idx, r=r, g=g, b=b, brightness=bright))
    return frames


def generate_calibration_frame(
    cursor: int,
    strand_length: int = CALIBRATION_TEMP_LENGTH,
) -> list[BulbFrame]:
    """Generate the End-of-Strand Calibration Wizard frame."""
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    pos = clamp(cursor, MIN_BULBS, length)
    warm_r, warm_g, warm_b = kelvin_to_rgb(2700)

    frames: list[BulbFrame] = []
    for idx in range(1, length + 1):
        if idx < pos:
            frames.append(BulbFrame(index=idx, r=warm_r, g=warm_g, b=warm_b, brightness=15))
        elif idx == pos:
            frames.append(BulbFrame(index=idx, r=0, g=255, b=0, brightness=100))
        else:
            frames.append(BulbFrame(index=idx, r=0, g=0, b=0, brightness=0))
    return frames
