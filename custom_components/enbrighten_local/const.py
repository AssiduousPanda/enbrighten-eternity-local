"""Constants for the Enbrighten Eternity Local integration."""

from __future__ import annotations

DOMAIN = "enbrighten_local"
VERSION = "0.0.11"
PLATFORMS = ["light", "number", "select", "sensor"]

# Network & Tuya LAN Protocol v3.5
DEFAULT_PORT = 6668
UDP_DISCOVERY_PORTS = (6666, 6667)
TUYA_PROTOCOL_VERSION = 3.5
DEFAULT_TIMEZONE = "America/Los_Angeles"
HEARTBEAT_INTERVAL_SECONDS = 25
RECONNECT_BASE_DELAY = 1.0
RECONNECT_MAX_DELAY = 60.0

# Tuya BLE Provisioning
TUYA_BLE_SERVICE_UUID = "0000fd50-0000-1000-8000-00805f9b34fb"
TUYA_BLE_WRITE_CHAR_UUID = "00000001-0000-1001-8001-00805f9b07d0"
TUYA_BLE_NOTIFY_CHAR_UUID = "00000002-0000-1001-8001-00805f9b07d0"
TUYA_MANUFACTURER_ID = 0x07D0  # 2000 - Hangzhou Tuya Information Technology Co., Ltd.

# Tuya Datapoints
DP_POWER = 20
DP_TIMER = 26
DP_DIRECTION = 101
DP_STRAND_LENGTH_CANDIDATES = (101, 105)
DP_DEFAULT_STRAND_LENGTH = 105
DP_BULB_MASK = 104
DP_STATE = 106

# Hardware Limits
MIN_BULBS = 1
MAX_BULBS = 200
CALIBRATION_TEMP_LENGTH = 150
KELVIN_MIN = 2200
KELVIN_MAX = 6000
KELVIN_PRESETS = (2200, 2700, 3000, 4000, 5000, 6000)
MIN_BLOCK_SIZE = 1
MAX_BLOCK_SIZE = 20
MAX_COLORS = 6

# Config Entry Keys
CONF_DEVICE_ID = "device_id"
CONF_LOCAL_KEY = "local_key"
CONF_IP_ADDRESS = "ip_address"
CONF_MAC_ADDRESS = "mac_address"
CONF_STRAND_LENGTH_DP = "strand_length_dp"
CONF_STRAND_LENGTH = "strand_length"
CONF_TIMEZONE = "timezone"

# Storage Keys
STORAGE_SCENES_KEY = f"{DOMAIN}_scenes"
STORAGE_ZONES_KEY = f"{DOMAIN}_zones"
STORAGE_VERSION = 1

# Frontend Card Hosting
FRONTEND_URL_BASE = f"/{DOMAIN}"
FRONTEND_CARD_FILENAME = "enbrighten-studio-card.js"
FRONTEND_CARD_URL = f"{FRONTEND_URL_BASE}/{FRONTEND_CARD_FILENAME}"
FRONTEND_CARD_VERSIONED_URL = f"{FRONTEND_CARD_URL}?v={VERSION}"

# All 21 Native Hardware Effects (exact B1 effect IDs from Enbrighten Eternity dp106)
HARDWARE_EFFECTS: dict[str, int] = {
    "Solid": 0x00,
    "Twinkle": 0x01,
    "Strobe": 0x02,
    "Pulse": 0x03,
    "Wave Chase": 0x04,
    "Chase": 0x05,
    "Wave": 0x06,
    "Fade Shift": 0x07,
    "Lightning": 0x08,
    "Flame": 0x09,
    "Stacking": 0x0A,
    "Chain": 0x0B,
    "Blocking": 0x0C,
    "Shuffle": 0x0D,
    "Collide": 0x10,
    "Vibe": 0x11,
    "Morph": 0x12,
    "Drift": 0x13,
    "Thunderstorm": 0x14,
    "Shimmer": 0x15,
    "Fade Melt": 0x16,
}
HARDWARE_EFFECT_NAMES: list[str] = list(HARDWARE_EFFECTS.keys())
HARDWARE_EFFECT_BY_ID: dict[int, str] = {v: k for k, v in HARDWARE_EFFECTS.items()}

# Static Strand Patterns
STATIC_PATTERN_ALTERNATING = "Alternating"
STATIC_PATTERN_COLOR_BLOCKS = "Color Blocks"
STATIC_PATTERNS: list[str] = [STATIC_PATTERN_ALTERNATING, STATIC_PATTERN_COLOR_BLOCKS]


def _scene(
    name: str,
    category: str,
    mode: str,
    effect: str,
    colors: list[str],
    speed: int = 0,
    brightness: int = 90,
    block_size: int = 1,
    kelvin: int | None = None,
    zones: list[str] | None = None,
) -> dict:
    data: dict = {
        "name": name,
        "category": category,
        "mode": mode,
        "effect": effect,
        "colors": colors,
        "speed": speed,
        "brightness": brightness,
        "block_size": block_size,
        "kelvin": kelvin,
        "bulb_overrides": {},
    }
    if zones:
        data["zones"] = zones
    return data


# Enbrighten App Scene Library (Architectural, Christmas/Winter, Holidays, Seasons/Nature, Celebration)
BUILTIN_SCENES: dict[str, dict] = {
    # Architectural & Everyday
    "Safeguard 2700K": _scene("Safeguard 2700K", "Architectural", "kelvin", "Solid", ["#FFB463"], 0, 75, 1, 2700),
    "Security Peaks": _scene("Security Peaks", "Architectural", "zone", "Solid", ["#FFCB8E"], 0, 100, 1, 3000, ["peaks", "corners"]),
    "Candlelight 2200K": _scene("Candlelight 2200K", "Architectural", "kelvin", "Solid", ["#FF9329"], 0, 70, 1, 2200),
    "Soft White 3000K": _scene("Soft White 3000K", "Architectural", "kelvin", "Solid", ["#FFCB8E"], 0, 85, 1, 3000),
    "Daylight 5000K": _scene("Daylight 5000K", "Architectural", "kelvin", "Solid", ["#FFF3E6"], 0, 90, 1, 5000),
    "Cool White 6000K": _scene("Cool White 6000K", "Architectural", "kelvin", "Solid", ["#E8F1FF"], 0, 90, 1, 6000),
    # Holidays (Christmas, Winter, & Seasonal Holidays)
    "Classic Christmas": _scene("Classic Christmas", "Holidays", "pattern", STATIC_PATTERN_ALTERNATING, ["#FF0000", "#00FF00", "#FFFFFF"], 0, 90, 1),
    "Candy Cane": _scene("Candy Cane", "Holidays", "pattern", STATIC_PATTERN_ALTERNATING, ["#FF0000", "#FFFFFF"], 0, 85, 1),
    "Santa's Helper": _scene("Santa's Helper", "Holidays", "hardware", "Chase", ["#FF0000", "#00FF00", "#FFFF00", "#FFFFFF"], 45, 90, 1),
    "Winter Wonderland": _scene("Winter Wonderland", "Holidays", "hardware", "Twinkle", ["#0088FF", "#66D9FF", "#FFFFFF"], 35, 85, 1),
    "Blue Icicle": _scene("Blue Icicle", "Holidays", "hardware", "Shimmer", ["#0044FF", "#00AAFF", "#FFFFFF"], 35, 80, 1),
    "North Pole": _scene("North Pole", "Holidays", "hardware", "Wave Chase", ["#FF0000", "#FFFFFF", "#00FF00"], 50, 90, 4),
    "Silent Night": _scene("Silent Night", "Holidays", "hardware", "Drift", ["#0011AA", "#0077FF", "#FFD700"], 25, 75, 1),
    "Evergreen & Gold": _scene("Evergreen & Gold", "Holidays", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#00AA00", "#FFAA00"], 0, 85, 4),
    "Frostbite": _scene("Frostbite", "Holidays", "hardware", "Fade Melt", ["#0077FF", "#00E5FF", "#FFFFFF"], 30, 85, 1),
    "Halloween Spooky": _scene("Halloween Spooky", "Holidays", "hardware", "Pulse", ["#FF5500", "#8800FF", "#00FF00"], 40, 90, 1),
    "Trick or Treat": _scene("Trick or Treat", "Holidays", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#FF5500", "#8800FF"], 0, 90, 4),
    "Haunted Storm": _scene("Haunted Storm", "Holidays", "hardware", "Thunderstorm", ["#5500FF", "#FF5500", "#FFFFFF"], 60, 95, 1),
    "Fourth of July": _scene("Fourth of July", "Holidays", "hardware", "Wave Chase", ["#FF0000", "#FFFFFF", "#0000FF"], 55, 95, 4),
    "Patriotic Static": _scene("Patriotic Static", "Holidays", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#FF0000", "#FFFFFF", "#0000FF"], 0, 90, 4),
    "Valentine's Glow": _scene("Valentine's Glow", "Holidays", "hardware", "Fade Melt", ["#E11D48", "#FB7185", "#FBCFE8"], 30, 85, 1),
    "St. Patrick's Day": _scene("St. Patrick's Day", "Holidays", "hardware", "Shimmer", ["#15803D", "#4ADE80", "#FACC15"], 40, 90, 1),
    "Easter Pastel": _scene("Easter Pastel", "Holidays", "hardware", "Drift", ["#F9A8D4", "#A5F3FC", "#FEF08A", "#C4B5FD"], 30, 85, 1),
    "Mardi Gras": _scene("Mardi Gras", "Holidays", "hardware", "Wave Chase", ["#6D28D9", "#FACC15", "#16A34A"], 50, 90, 2),
    "Thanksgiving Harvest": _scene("Thanksgiving Harvest", "Holidays", "hardware", "Fade Shift", ["#B45309", "#EA580C", "#FACC15", "#7C2D12"], 25, 85, 1),
    "New Year's Sparkle": _scene("New Year's Sparkle", "Holidays", "hardware", "Twinkle", ["#FACC15", "#FFFFFF", "#CBD5E1"], 55, 95, 1),
    "Hanukkah": _scene("Hanukkah", "Holidays", "hardware", "Wave", ["#1D4ED8", "#60A5FA", "#FFFFFF"], 30, 85, 1),
    "Cinco de Mayo": _scene("Cinco de Mayo", "Holidays", "hardware", "Blocking", ["#16A34A", "#FFFFFF", "#DC2626"], 45, 90, 2),
    "Diwali": _scene("Diwali", "Holidays", "hardware", "Flame", ["#F59E0B", "#EA580C", "#EC4899", "#FDE047"], 40, 90, 1),
    # Seasons & Nature
    "Spring Bloom": _scene("Spring Bloom", "Seasons", "hardware", "Fade Melt", ["#4ADE80", "#F472B6", "#FDE047"], 25, 85, 1),
    "Summer Sunset": _scene("Summer Sunset", "Seasons", "hardware", "Drift", ["#F97316", "#EC4899", "#7C3AED", "#FACC15"], 30, 85, 1),
    "Autumn Leaves": _scene("Autumn Leaves", "Seasons", "hardware", "Fade Shift", ["#DC2626", "#EA580C", "#D97706", "#FACC15"], 30, 85, 1),
    "Ocean Breeze": _scene("Ocean Breeze", "Seasons", "hardware", "Wave", ["#0369A1", "#06B6D4", "#99F6E4"], 30, 85, 1),
    "Northern Lights": _scene("Northern Lights", "Seasons", "hardware", "Morph", ["#10B981", "#06B6D4", "#6366F1", "#A855F7"], 35, 85, 1),
    "Campfire": _scene("Campfire", "Seasons", "hardware", "Flame", ["#DC2626", "#F97316", "#FACC15"], 45, 85, 1),
    "Tropical Paradise": _scene("Tropical Paradise", "Seasons", "hardware", "Vibe", ["#06B6D4", "#F43F5E", "#FACC15", "#22C55E"], 40, 90, 1),
    "Starlight": _scene("Starlight", "Seasons", "hardware", "Twinkle", ["#1E3A8A", "#E0F2FE", "#FEF9C3"], 25, 80, 1),
    # Celebration & Sports
    "Pride": _scene("Pride", "Celebration", "hardware", "Morph", ["#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"], 40, 90, 1),
    "Seahawks": _scene("Seahawks", "Celebration", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#002244", "#69BE28", "#A5ACAF"], 0, 90, 3),
    "Birthday Party": _scene("Birthday Party", "Celebration", "hardware", "Shuffle", ["#EC4899", "#3B82F6", "#FACC15", "#22C55E", "#A855F7"], 55, 95, 1),
    "Neon Vibe": _scene("Neon Vibe", "Celebration", "hardware", "Vibe", ["#EC4899", "#06B6D4", "#8B5CF6"], 50, 90, 1),
    "Game Day Red": _scene("Game Day Red", "Celebration", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#DC2626", "#FFFFFF"], 0, 90, 2),
    "Game Day Blue": _scene("Game Day Blue", "Celebration", "pattern", STATIC_PATTERN_COLOR_BLOCKS, ["#1D4ED8", "#FACC15"], 0, 90, 2),
}

# Services
SERVICE_SET_HARDWARE_SCENE = "set_hardware_scene"
SERVICE_SET_STATIC_BLOCK_PATTERN = "set_static_block_pattern"
SERVICE_SET_PER_BULB_FRAME = "set_per_bulb_frame"
SERVICE_RUN_CUSTOM_ANIMATION = "run_custom_animation"
SERVICE_SAVE_SCENE = "save_scene"
SERVICE_UPDATE_SCENE = "update_scene"
SERVICE_DELETE_SCENE = "delete_scene"
SERVICE_SAVE_ZONE_MAP = "save_zone_map"
SERVICE_START_CALIBRATION = "start_calibration"
SERVICE_STEP_CALIBRATION = "step_calibration"
SERVICE_COMMIT_CALIBRATION = "commit_calibration"
SERVICE_CANCEL_CALIBRATION = "cancel_calibration"
