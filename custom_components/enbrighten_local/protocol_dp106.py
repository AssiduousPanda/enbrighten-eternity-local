"""Pure-Python dp106 hex codec and frame generator for Enbrighten Eternity Lights."""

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

MODE_KELVIN = 0x01
MODE_HARDWARE_EFFECT = 0x02
MODE_PER_BULB = 0x03
MODE_SCENE = 0x04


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
        """Encode puck as 10-char hex: II W R G B (index, white, red, green, blue)."""
        idx = max(1, min(MAX_BULBS, int(self.index)))
        scale = max(0, min(100, int(self.brightness))) / 100.0
        r = max(0, min(255, round(self.r * scale)))
        g = max(0, min(255, round(self.g * scale)))
        b = max(0, min(255, round(self.b * scale)))
        w = max(0, min(255, round(self.w * scale)))
        return f"{idx:02x}{w:02x}{r:02x}{g:02x}{b:02x}"

    @classmethod
    def from_hex(cls, chunk: str) -> BulbFrame:
        """Decode a 10-char hex puck frame."""
        if len(chunk) != 10:
            raise ValueError(f"Expected 10-char bulb hex, got {len(chunk)}")
        idx = int(chunk[0:2], 16)
        w = int(chunk[2:4], 16)
        r = int(chunk[4:6], 16)
        g = int(chunk[6:8], 16)
        b = int(chunk[8:10], 16)
        brightness = 100 if (r or g or b or w) else 0
        return cls(index=idx, r=r, g=g, b=b, brightness=brightness, w=w)


@dataclass(slots=True)
class Dp106State:
    """Decoded representation of the Tuya dp106 payload."""

    power: bool = True
    mode: int = MODE_HARDWARE_EFFECT
    effect_id: int = HARDWARE_EFFECTS["Solid"]
    brightness: int = 100  # 1..100 %
    speed: int = 50  # 0..100 % (0 freezes motion)
    direction: int = 0  # 0 = forward, 1 = reverse
    kelvin: int | None = None
    colors: list[tuple[int, int, int]] = field(default_factory=lambda: [(255, 255, 255)])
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


def kelvin_to_rgb(kelvin: int) -> tuple[int, int, int]:
    """Convert Kelvin (2200K..6000K) to an approximate RGB color."""
    k = clamp(kelvin, KELVIN_MIN, KELVIN_MAX) / 100.0
    if k <= 66:
        r = 255.0
        g = 99.4708025861 * math.log(k) - 161.1195681661
        if k <= 19:
            b = 0.0
        else:
            b = 138.5177312231 * math.log(k - 10.0) - 305.0447927307
    else:
        r = 329.698727446 * ((k - 60.0) ** -0.1332047592)
        g = 288.1221695283 * ((k - 60.0) ** -0.0755148492)
        b = 255.0
    return (clamp(round(r), 0, 255), clamp(round(g), 0, 255), clamp(round(b), 0, 255))


def kelvin_to_warm_cool(kelvin: int) -> tuple[int, int]:
    """Convert Kelvin (2200K..6000K) to (warm_0_255, cool_0_255) channel weights."""
    k = clamp(kelvin, KELVIN_MIN, KELVIN_MAX)
    ratio = (k - KELVIN_MIN) / float(KELVIN_MAX - KELVIN_MIN)
    cool = clamp(round(ratio * 255), 0, 255)
    warm = 255 - cool
    return warm, cool


def encode_bulb_mask(active_indices: Iterable[int], strand_length: int) -> str:
    """Pack 1-based active bulb indices into a little-endian bitmask hex string."""
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    byte_count = math.ceil(length / 8)
    buf = bytearray(byte_count)
    for idx in active_indices:
        if 1 <= idx <= length:
            zero_based = idx - 1
            buf[zero_based // 8] |= 1 << (zero_based % 8)
    return buf.hex()


def decode_bulb_mask(mask_hex: str, strand_length: int) -> list[int]:
    """Unpack a bitmask hex string into sorted 1-based active bulb indices."""
    length = clamp(strand_length, MIN_BULBS, MAX_BULBS)
    if not mask_hex:
        return []
    raw = bytes.fromhex(mask_hex)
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
    """Serialize a Dp106State into the Enbrighten dp106 hex string format."""
    power_flag = 0x12 if state.power else 0x02
    mode = clamp(state.mode, 1, 255)
    effect_id = clamp(state.effect_id, 1, 255)
    brightness_1000 = clamp(round(clamp(state.brightness, 0, 100) * 10), 0, 1000)
    speed = clamp(state.speed, 0, 100)
    direction = 1 if state.direction else 0
    kelvin = clamp(state.kelvin, KELVIN_MIN, KELVIN_MAX) if state.kelvin is not None else 0

    colors = list(state.colors[:MAX_COLORS]) if state.colors else [(255, 255, 255)]
    if state.kelvin is not None and not state.colors:
        colors = [kelvin_to_rgb(kelvin)]

    header = (
        f"{power_flag:02x}"
        f"{mode:02x}"
        f"{effect_id:02x}"
        f"{brightness_1000:04x}"
        f"{speed:02x}"
        f"{direction:02x}"
        f"{kelvin:04x}"
        f"{len(colors):02x}"
    )

    w_channel = 0xFF if state.kelvin is not None else 0x00
    color_parts = []
    for r, g, b in colors:
        color_parts.append(
            f"{w_channel:02x}{clamp(r, 0, 255):02x}{clamp(g, 0, 255):02x}{clamp(b, 0, 255):02x}"
        )

    segments = [header, *color_parts]

    if state.bulb_mask is not None:
        max_idx = max(state.bulb_mask) if state.bulb_mask else MIN_BULBS
        mask_hex = encode_bulb_mask(state.bulb_mask, max(max_idx, MIN_BULBS))
        segments.append(f"M{mask_hex}")

    if state.per_bulb_frames:
        frames_hex = "".join(frame.to_hex() for frame in state.per_bulb_frames)
        segments.append(f"F{frames_hex}")

    return "#".join(segments)


def decode_dp106(payload: str) -> Dp106State:
    """Deserialize an Enbrighten dp106 hex string into a Dp106State."""
    if not payload or not isinstance(payload, str):
        raise ValueError("dp106 payload must be a non-empty string")

    parts = payload.strip().split("#")
    header = parts[0]

    # Standard Enbrighten-local 20-char (10-byte) header
    if len(header) == 20:
        power_flag = int(header[0:2], 16)
        power = (power_flag & 0x10) != 0
        mode = int(header[2:4], 16)
        effect_id = int(header[4:6], 16)
        brightness_1000 = int(header[6:10], 16)
        brightness = clamp(round(brightness_1000 / 10.0), 0, 100)
        speed = clamp(int(header[10:12], 16), 0, 100)
        direction = int(header[12:14], 16) & 0x01
        kelvin_raw = int(header[14:18], 16)
        kelvin = kelvin_raw if KELVIN_MIN <= kelvin_raw <= KELVIN_MAX else None

        colors: list[tuple[int, int, int]] = []
        bulb_mask: list[int] | None = None
        per_bulb_frames: list[BulbFrame] | None = None

        for seg in parts[1:]:
            if not seg:
                continue
            if seg.startswith("M"):
                mask_hex = seg[1:]
                bulb_mask = decode_bulb_mask(mask_hex, max(len(mask_hex) * 4, 1))
            elif seg.startswith("F"):
                raw_frames = seg[1:]
                if len(raw_frames) % 10 != 0:
                    raise ValueError("Invalid per-bulb frame segment length")
                per_bulb_frames = [
                    BulbFrame.from_hex(raw_frames[i : i + 10])
                    for i in range(0, len(raw_frames), 10)
                ]
            elif len(seg) == 8:
                r = int(seg[2:4], 16)
                g = int(seg[4:6], 16)
                b = int(seg[6:8], 16)
                colors.append((r, g, b))

        if not colors:
            colors = [kelvin_to_rgb(kelvin)] if kelvin else [(255, 255, 255)]

        return Dp106State(
            power=power,
            mode=mode,
            effect_id=effect_id,
            brightness=brightness,
            speed=speed,
            direction=direction,
            kelvin=kelvin,
            colors=colors,
            bulb_mask=bulb_mask,
            per_bulb_frames=per_bulb_frames,
        )

    # Fallback parser for compact native Tuya/enbrighten2mqtt strings like '120501f403e81#00ff0000'
    if len(header) >= 12:
        power = int(header[0:2], 16) != 0
        effect_id = clamp(int(header[2:4], 16), 1, len(HARDWARE_EFFECTS))
        speed = clamp(round(int(header[4:8], 16) / 10.0), 0, 100)
        brightness = clamp(round(int(header[8:12], 16) / 10.0), 0, 100)
        colors = []
        for seg in parts[1:]:
            if len(seg) == 8:
                colors.append((int(seg[2:4], 16), int(seg[4:6], 16), int(seg[6:8], 16)))
        return Dp106State(
            power=power,
            mode=MODE_HARDWARE_EFFECT,
            effect_id=effect_id,
            brightness=brightness,
            speed=speed,
            colors=colors or [(255, 255, 255)],
        )

    raise ValueError(f"Unrecognized dp106 header format: {header!r}")


def generate_static_block_frame(
    colors: list[tuple[int, int, int]],
    block_size: int,
    strand_length: int,
    brightness: int = 100,
    bulb_mask: list[int] | None = None,
) -> list[BulbFrame]:
    """Generate a static per-bulb frame alternating palette colors every N pucks.

    block_size=1 produces Alternating; block_size=2..20 produces Color Blocks.
    """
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
    """Generate the End-of-Strand Calibration Wizard frame.

    Bulbs 1..(cursor - 1) -> dim warm white (2700K at 15%).
    Bulb cursor -> bright green (#00FF00 at 100%).
    Remaining bulbs -> off.
    """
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
