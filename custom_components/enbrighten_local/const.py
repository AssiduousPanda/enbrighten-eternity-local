"""Constants for the Enbrighten Eternity Local integration."""

from __future__ import annotations

DOMAIN = "enbrighten_local"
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

# All 21 Native Hardware Effects (ordered with deterministic hardware IDs)
HARDWARE_EFFECTS: dict[str, int] = {
    "Solid": 0x01,
    "Fade Melt": 0x02,
    "Fade Shift": 0x03,
    "Strobe": 0x04,
    "Pulse": 0x05,
    "Twinkle": 0x06,
    "Shimmer": 0x07,
    "Chase": 0x08,
    "Wave": 0x09,
    "Wave Chase": 0x0A,
    "Collide": 0x0B,
    "Stacking": 0x0C,
    "Chain": 0x0D,
    "Blocking": 0x0E,
    "Drift": 0x0F,
    "Shuffle": 0x10,
    "Flame": 0x11,
    "Lightning": 0x12,
    "Thunderstorm": 0x13,
    "Morph": 0x14,
    "Vibe": 0x15,
}
HARDWARE_EFFECT_NAMES: list[str] = list(HARDWARE_EFFECTS.keys())
HARDWARE_EFFECT_BY_ID: dict[int, str] = {v: k for k, v in HARDWARE_EFFECTS.items()}

# Static Strand Patterns
STATIC_PATTERN_ALTERNATING = "Alternating"
STATIC_PATTERN_COLOR_BLOCKS = "Color Blocks"
STATIC_PATTERNS: list[str] = [STATIC_PATTERN_ALTERNATING, STATIC_PATTERN_COLOR_BLOCKS]

# Built-in Architectural & Holiday Scene Presets
BUILTIN_SCENES: dict[str, dict] = {
    "Seahawks": {
        "name": "Seahawks",
        "mode": "pattern",
        "effect": STATIC_PATTERN_COLOR_BLOCKS,
        "colors": ["#002244", "#69BE28", "#A5ACAF"],
        "speed": 0,
        "brightness": 90,
        "block_size": 3,
        "kelvin": None,
        "bulb_overrides": {},
    },
    "Candy Cane": {
        "name": "Candy Cane",
        "mode": "pattern",
        "effect": STATIC_PATTERN_ALTERNATING,
        "colors": ["#FF0000", "#FFFFFF"],
        "speed": 0,
        "brightness": 85,
        "block_size": 2,
        "kelvin": None,
        "bulb_overrides": {},
    },
    "Blue Icicle": {
        "name": "Blue Icicle",
        "mode": "hardware",
        "effect": "Shimmer",
        "colors": ["#0077FF", "#66D9FF", "#E6F7FF"],
        "speed": 35,
        "brightness": 80,
        "block_size": 1,
        "kelvin": None,
        "bulb_overrides": {},
    },
    "Safeguard 2700K": {
        "name": "Safeguard 2700K",
        "mode": "kelvin",
        "effect": "Solid",
        "colors": ["#FFAA44"],
        "speed": 0,
        "brightness": 70,
        "block_size": 1,
        "kelvin": 2700,
        "bulb_overrides": {},
    },
    "Security Peaks": {
        "name": "Security Peaks",
        "mode": "zone",
        "effect": "Solid",
        "colors": ["#FFE4B5"],
        "speed": 0,
        "brightness": 100,
        "block_size": 1,
        "kelvin": 3000,
        "zones": ["peaks", "corners"],
        "bulb_overrides": {},
    },
    "Mardi Gras": {
        "name": "Mardi Gras",
        "mode": "hardware",
        "effect": "Wave Chase",
        "colors": ["#461D7C", "#FDD023", "#00843D"],
        "speed": 50,
        "brightness": 90,
        "block_size": 2,
        "kelvin": None,
        "bulb_overrides": {},
    },
    "Pride": {
        "name": "Pride",
        "mode": "hardware",
        "effect": "Morph",
        "colors": ["#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"],
        "speed": 40,
        "brightness": 90,
        "block_size": 1,
        "kelvin": None,
        "bulb_overrides": {},
    },
}

# Services
SERVICE_SET_HARDWARE_SCENE = "set_hardware_scene"
SERVICE_SET_STATIC_BLOCK_PATTERN = "set_static_block_pattern"
SERVICE_SET_PER_BULB_FRAME = "set_per_bulb_frame"
SERVICE_RUN_CUSTOM_ANIMATION = "run_custom_animation"
SERVICE_SAVE_SCENE = "save_scene"
SERVICE_SAVE_ZONE_MAP = "save_zone_map"
SERVICE_START_CALIBRATION = "start_calibration"
SERVICE_STEP_CALIBRATION = "step_calibration"
SERVICE_COMMIT_CALIBRATION = "commit_calibration"
SERVICE_CANCEL_CALIBRATION = "cancel_calibration"
