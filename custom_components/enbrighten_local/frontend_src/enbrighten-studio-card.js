/**
 * Enbrighten Eternity Studio Card (Zero-Cloud Self-Contained ES Module)
 * Uses native Home Assistant theme tokens so it adapts cleanly to Light & Dark dashboards.
 */

const HARDWARE_EFFECTS = [
  "Blocking",
  "Chain",
  "Chase",
  "Collide",
  "Drift",
  "Fade Melt",
  "Fade Shift",
  "Flame",
  "Lightning",
  "Morph",
  "Pulse",
  "Shimmer",
  "Shuffle",
  "Solid",
  "Stacking",
  "Strobe",
  "Thunderstorm",
  "Twinkle",
  "Wave",
  "Wave Chase",
  "Vibe",
];

const EFFECT_ICONS = {
  Solid: '<circle cx="12" cy="12" r="6" fill="currentColor"/>',
  Blocking: '<rect x="3" y="8" width="5" height="8" rx="1" fill="currentColor"/><rect x="10" y="8" width="5" height="8" rx="1" fill="currentColor" opacity="0.65"/><rect x="17" y="8" width="4" height="8" rx="1" fill="currentColor" opacity="0.35"/>',
  Chain: '<path d="M9 12h6M7 15H6a3 3 0 0 1 0-6h1m10 0h1a3 3 0 0 1 0 6h-1" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>',
  Chase: '<path d="M4 12h12m-4-4 4 4-4 4m5-8 4 4-4 4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  Collide: '<path d="M3 12h6m-3-3 3 3-3 3m15-3h-6m3-3-3 3 3 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  Drift: '<path d="M3 9c3-2 6 2 9 0s6 2 9 0M3 15c3-2 6 2 9 0s6 2 9 0" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>',
  "Fade Melt": '<path d="M12 3s6 6.2 6 10.5a6 6 0 1 1-12 0C6 9.2 12 3 12 3z" stroke="currentColor" stroke-width="1.8" fill="none"/>',
  "Fade Shift": '<rect x="4" y="6" width="10" height="8" rx="2" stroke="currentColor" stroke-width="1.8" fill="none"/><rect x="10" y="10" width="10" height="8" rx="2" fill="currentColor" opacity="0.35" stroke="currentColor" stroke-width="1.8"/>',
  Flame: '<path d="M12 3c2 3 5 5.2 5 9a5 5 0 0 1-10 0c0-2.5 1.5-4.3 2.5-5.5.2 1.8 1.4 2.5 1.4 2.5S11 6 12 3z" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round"/>',
  Lightning: '<path d="M13 2 5 13h6l-1 9 9-12h-6l0-8z" fill="currentColor"/>',
  Thunderstorm: '<path d="M6 14h11a3.5 3.5 0 0 0 .5-6.95A5 5 0 0 0 7.7 6.5 3.5 3.5 0 0 0 6 14z" stroke="currentColor" stroke-width="1.7" fill="none"/><path d="M12 14l-2 4h3l-1 4 4-5h-3l1-3" fill="currentColor"/>',
  Morph: '<path d="M7 12c0-2.5 2-4 4-4s3 2 5 4 3 4 1 4-3-2-5-4-3-4-5-4z" stroke="currentColor" stroke-width="1.8" fill="none"/>',
  Pulse: '<path d="M3 12h4l2.5-6 4 12 2.5-6H21" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  Shimmer: '<path d="M12 3l1.6 4.4L18 9l-4.4 1.6L12 15l-1.6-4.4L6 9l4.4-1.6L12 3zm6 11 .9 2.1L21 17l-2.1.9L18 20l-.9-2.1L15 17l2.1-.9L18 14z" fill="currentColor"/>',
  Shuffle: '<path d="M16 4h4v4m-4 12h4v-4M4 7h4l8 10h4M4 17h4l2-2.5M14 9.5 16 7h4" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  Stacking: '<rect x="5" y="16" width="14" height="3" rx="1" fill="currentColor"/><rect x="5" y="11" width="14" height="3" rx="1" fill="currentColor" opacity="0.75"/><rect x="5" y="6" width="14" height="3" rx="1" fill="currentColor" opacity="0.45"/>',
  Strobe: '<circle cx="12" cy="12" r="3.5" fill="currentColor"/><path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1m0-12.8-2.1 2.1m-8.6 8.6-2.1 2.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
  Twinkle: '<path d="M12 4l1.2 4.8L18 10l-4.8 1.2L12 16l-1.2-4.8L6 10l4.8-1.2L12 4z" fill="currentColor"/><circle cx="18.5" cy="17.5" r="1.5" fill="currentColor"/><circle cx="5.5" cy="17.5" r="1.2" fill="currentColor"/>',
  Wave: '<path d="M2 12c2-4 4-4 6 0s4 4 6 0 4-4 6 0" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>',
  "Wave Chase": '<path d="M2 9c2-3 4-3 6 0s4 3 6 0 4-3 6 0M2 15c2-3 4-3 6 0s4 3 6 0 4-3 6 0" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>',
  Vibe: '<path d="M4 12v0m4-4v8m4-11v14m4-11v8m4-4v0" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
};

const EFFECT_DESCRIPTIONS = {
  Alternating: "Static 1-puck-per-color pattern across the strand with zero motion.",
  "Color Blocks": "Static repeating chunks of N pucks per palette color with zero motion.",
  Solid: "Holds your palette steady across the strand with no motion.",
  Blocking: "Groups pucks into multi-bulb color blocks that step down the roofline.",
  Chain: "Linked short bursts of each palette color march end-to-end with dark gaps.",
  Chase: "Bright moving runner pucks chase down the strand over a dim backdrop.",
  Collide: "Two pulses launch from opposite ends, meet at the peak, and bounce back.",
  Drift: "Soft, slow-gliding color bands drift smoothly along the roofline.",
  "Fade Melt": "Adjacent palette colors smoothly melt and cross-blend along the strand.",
  "Fade Shift": "The strand gently fades down and transitions to the next palette color.",
  Flame: "Organic warm flickering mimicking candlelight or hearth embers.",
  Lightning: "Dark roofline punctuated by sudden crisp white-blue bursts.",
  Morph: "Smooth continuous color blending across all pucks.",
  Pulse: "The entire strand breathes smoothly up and down in brightness together.",
  Shimmer: "Sparkling brightness ripples across your palette.",
  Shuffle: "Periodically randomizes which palette color sits on each puck.",
  Stacking: "Pucks race down the strand and pile up from the far end until full.",
  Strobe: "Rapid high-contrast flashes cycling through your palette.",
  Thunderstorm: "Moody rolling storm-blue glow interrupted by bright lightning strikes.",
  Twinkle: "Individual pucks softly brighten and dim independently like stars.",
  Wave: "A smooth sinusoidal brightness and color wave rolls across the roofline.",
  "Wave Chase": "Overlapping bright wave crests actively chase each other down the strand.",
  Vibe: "Signature ambient multi-color blend with smooth organic brightness swells.",
};

const KELVIN_PRESETS = [2200, 2700, 3000, 4000, 5000, 6000];
const KELVIN_HEX = {
  2200: "#FF9329",
  2700: "#FFB463",
  3000: "#FFCB8E",
  4000: "#FFE3C2",
  5000: "#FFF3E6",
  6000: "#E8F1FF",
};

const FALLBACK_SCENES = {
  "Safeguard 2700K": { name: "Safeguard 2700K", category: "Architectural", effect: "Solid", colors: ["#FFB463"], speed: 0, brightness: 75, block_size: 1, kelvin: 2700 },
  "Security Peaks": { name: "Security Peaks", category: "Architectural", effect: "Solid", colors: ["#FFCB8E"], speed: 0, brightness: 100, block_size: 1, kelvin: 3000 },
  "Classic Christmas": { name: "Classic Christmas", category: "Holidays", effect: "Alternating", colors: ["#DC2626", "#16A34A", "#FFF8E7"], speed: 0, brightness: 90, block_size: 1 },
  "Candy Cane": { name: "Candy Cane", category: "Holidays", effect: "Alternating", colors: ["#FF1E1E", "#FFFFFF"], speed: 0, brightness: 85, block_size: 2 },
  "Blue Icicle": { name: "Blue Icicle", category: "Holidays", effect: "Shimmer", colors: ["#0077FF", "#66D9FF", "#E6F7FF"], speed: 35, brightness: 80, block_size: 1 },
  "Halloween Spooky": { name: "Halloween Spooky", category: "Holidays", effect: "Pulse", colors: ["#F97316", "#7E22CE", "#22C55E"], speed: 40, brightness: 90, block_size: 1 },
  "Fourth of July": { name: "Fourth of July", category: "Holidays", effect: "Wave Chase", colors: ["#DC2626", "#FFFFFF", "#2563EB"], speed: 55, brightness: 95, block_size: 2 },
  "Mardi Gras": { name: "Mardi Gras", category: "Holidays", effect: "Wave Chase", colors: ["#6D28D9", "#FACC15", "#16A34A"], speed: 50, brightness: 90, block_size: 2 },
  "Northern Lights": { name: "Northern Lights", category: "Seasons", effect: "Morph", colors: ["#10B981", "#06B6D4", "#6366F1", "#A855F7"], speed: 35, brightness: 85, block_size: 1 },
  Seahawks: { name: "Seahawks", category: "Celebration", effect: "Color Blocks", colors: ["#002244", "#69BE28", "#A5ACAF"], speed: 0, brightness: 90, block_size: 3 },
  Pride: { name: "Pride", category: "Celebration", effect: "Morph", colors: ["#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"], speed: 40, brightness: 90, block_size: 1 },
};

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function sanitizeColor(value) {
  const str = String(value ?? "").trim();
  return /^#[0-9a-fA-F]{6}$/.test(str) ? str : "#FFFFFF";
}

function hexToRgb(hex) {
  const c = sanitizeColor(hex).slice(1);
  return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)];
}

function rgbToHex(r, g, b) {
  const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));
  return "#" + [clamp(r), clamp(g), clamp(b)].map((v) => v.toString(16).padStart(2, "0")).join("");
}

function lerpHex(hexA, hexB, t) {
  const a = hexToRgb(hexA);
  const b = hexToRgb(hexB);
  return rgbToHex(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t);
}

function samplePalette(cols, u) {
  if (cols.length <= 1) return cols[0] || "#FFFFFF";
  const pos = (((u % 1) + 1) % 1) * cols.length;
  const i0 = Math.floor(pos) % cols.length;
  const i1 = (i0 + 1) % cols.length;
  return lerpHex(cols[i0], cols[i1], pos - Math.floor(pos));
}

function pseudoHash(n) {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

class EnbrightenStudioCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {
      entity: "light.eternity_eave_lights",
      speed_entity: "number.eternity_eave_lights_speed",
      block_size_entity: "number.eternity_eave_lights_block_size",
      strand_length_entity: "number.eternity_eave_lights_strand_length",
      scene_entity: "select.eternity_eave_lights_scene",
      diagnostics_entity: "sensor.eternity_eave_lights_diagnostics",
      title: "Eternity Eave Lights",
    };
    this._hass = null;
    this._openSections = new Set(["speed", "effects"]);
    this._sceneCategory = "All";
    this._palette = ["#002244", "#69BE28", "#A5ACAF"];
    this._paintColor = "#69BE28";
    this._paintMode = false;
    this._perBulbOverrides = {};
    this._activeZoneFilter = "all";
    this._phase = 0;
    this._animTimer = null;
    this._calibrationOpen = false;
    this._saveModalOpen = false;
    this._editSceneName = null;
    this._confirmDeleteScene = false;
    this._editingPalette = false;
    this._lastHassFingerprint = null;
    this._isDragging = false;
    this._pendingRender = false;
  }

  setConfig(config) {
    this._config = { ...this._config, ...config };
    this._render();
  }

  getCardSize() {
    return 8;
  }

  static getStubConfig() {
    return {
      entity: "light.eternity_eave_lights",
      title: "Eternity Eave Lights",
    };
  }

  connectedCallback() {
    if (!this._animTimer) {
      this._animTimer = window.setInterval(() => {
        const snap = this._snapshot();
        if (snap.power && snap.speed > 0 && !this._calibrationOpen) {
          this._phase += 0.05 + (snap.speed / 100) * 0.25;
          this._updateRooflineSvg(snap);
        }
      }, 90);
    }
    this._render();
  }

  disconnectedCallback() {
    if (this._animTimer) {
      window.clearInterval(this._animTimer);
      this._animTimer = null;
    }
  }

  _resolveEntities(hass = this._hass) {
    const states = hass?.states || {};
    const find = (preferred, prefix, mustContain) => {
      if (preferred && states[preferred]) return preferred;
      const keys = Object.keys(states).filter((k) => k.startsWith(prefix));
      return keys.find((k) => k.includes(mustContain)) || keys.find((k) => k.includes("eternity")) || preferred;
    };
    return {
      light: find(this._config.entity, "light.", "eternity"),
      speed: find(this._config.speed_entity, "number.", "speed"),
      blockSize: find(this._config.block_size_entity, "number.", "block_size"),
      strandLength: find(this._config.strand_length_entity, "number.", "strand_length"),
      scene: find(this._config.scene_entity, "select.", "scene"),
      diagnostics: find(this._config.diagnostics_entity, "sensor.", "diagnostics"),
    };
  }

  _computeHassFingerprint(snap) {
    const sceneKeys = Object.keys(snap.scenes || {})
      .sort()
      .map((k) => `${k}:${snap.scenes[k]?.category || ""}`)
      .join(",");
    return JSON.stringify([
      snap.power,
      snap.brightness,
      snap.speed,
      snap.blockSize,
      snap.strandLength,
      snap.effect,
      snap.kelvin,
      snap.activeScene,
      snap.connected,
      snap.colors,
      sceneKeys,
      snap.calibration?.active,
      snap.calibration?.cursor,
    ]);
  }

  _hasActiveInputOrModal() {
    if (this._isDragging || this._saveModalOpen || this._editSceneName) return true;
    const active = this.shadowRoot?.activeElement;
    return Boolean(active && (active.tagName === "INPUT" || active.tagName === "SELECT"));
  }

  set hass(hass) {
    this._hass = hass;
    const snap = this._snapshot();
    const fp = this._computeHassFingerprint(snap);
    if (fp === this._lastHassFingerprint) {
      return;
    }
    this._lastHassFingerprint = fp;
    if (Array.isArray(snap.colors) && snap.colors.length > 0 && !this._editingPalette) {
      this._palette = snap.colors.map(sanitizeColor);
    }
    this._calibrationOpen = Boolean(snap.calibration && snap.calibration.active);
    if (this._hasActiveInputOrModal()) {
      this._pendingRender = true;
      return;
    }
    this._render();
  }

  _snapshot() {
    const hass = this._hass;
    const ids = this._resolveEntities(hass);
    const light = hass?.states?.[ids.light];
    const speedState = hass?.states?.[ids.speed];
    const blockState = hass?.states?.[ids.blockSize];
    const lengthState = hass?.states?.[ids.strandLength];
    const sceneState = hass?.states?.[ids.scene];
    const diag = hass?.states?.[ids.diagnostics];
    const attrs = diag?.attributes || {};

    return {
      ids,
      power: light ? light.state === "on" : false,
      brightness:
        typeof attrs.brightness === "number"
          ? attrs.brightness
          : light?.attributes?.brightness
            ? Math.round((light.attributes.brightness / 255) * 100)
            : 90,
      speed:
        typeof attrs.speed === "number"
          ? attrs.speed
          : speedState
            ? Number(speedState.state) || 0
            : 0,
      blockSize:
        typeof attrs.block_size === "number"
          ? attrs.block_size
          : blockState
            ? Number(blockState.state) || 1
            : 1,
      strandLength:
        typeof attrs.strand_length === "number"
          ? attrs.strand_length
          : lengthState
            ? Number(lengthState.state) || 36
            : 36,
      effect: attrs.effect || light?.attributes?.effect || "Solid",
      kelvin: attrs.kelvin || light?.attributes?.color_temp_kelvin || null,
      activeScene: attrs.active_scene || sceneState?.state || null,
      colors: attrs.colors || this._palette,
      connected: diag ? diag.state === "connected" : Boolean(light && light.state !== "unavailable"),
      scenes: attrs.scenes || FALLBACK_SCENES,
      zones: attrs.zones || {},
      calibration: attrs.calibration || { active: false, cursor: 1, landmarks: {} },
    };
  }

  _callService(domain, service, data = {}) {
    if (!this._hass) return;
    Promise.resolve(this._hass.callService(domain, service, data)).catch((err) => {
      // Surface service failures in console for troubleshooting
      console.error(`[enbrighten-studio-card] ${domain}.${service} failed:`, err);
    });
  }

  _toggleSection(key) {
    if (this._openSections.has(key)) {
      this._openSections.delete(key);
    } else {
      this._openSections.add(key);
    }
    this._render();
  }

  _puckCoords(count) {
    const pts = [];
    for (let i = 0; i < count; i++) {
      const t = i / Math.max(1, count - 1);
      const x = 28 + t * 584;
      let y = 84;
      if (t >= 0.33 && t <= 0.67) {
        const local = (t - 0.33) / 0.34;
        const peak = 1 - Math.abs(local - 0.5) * 2;
        y = 84 - peak * 56;
      }
      pts.push({ idx: i + 1, x, y });
    }
    return pts;
  }

  _evaluateEffect(idx, total, cols, snap) {
    const i = idx - 1;
    const n = Math.max(1, total);
    const cLen = cols.length;
    const norm = i / n;
    const b = Math.max(0.18, (snap.brightness || 90) / 100);
    const phase = this._phase;

    switch (snap.effect) {
      case "Alternating":
      case "Solid":
        return { color: cols[i % cLen], opacity: b };
      case "Color Blocks":
        return { color: cols[Math.floor(i / Math.max(1, snap.blockSize)) % cLen], opacity: b };
      case "Blocking": {
        const shift = Math.floor(phase * 1.2);
        return { color: cols[Math.floor((i + shift) / Math.max(2, snap.blockSize)) % cLen], opacity: b };
      }
      case "Chain": {
        const m = (((i - Math.floor(phase * 3)) % 6) + 6) % 6;
        if (m >= 4) return { color: "#1d2330", opacity: 0.2 };
        const seg = Math.floor((i - Math.floor(phase * 3)) / 6);
        return { color: cols[((seg % cLen) + cLen) % cLen], opacity: b };
      }
      case "Chase": {
        const head = Math.floor(phase * 4) % n;
        const dist = ((head - i) % n + n) % n;
        if (dist < 4) return { color: cols[Math.floor(phase * 0.5) % cLen], opacity: b * (1 - dist * 0.22) };
        return { color: cols[(i + 1) % cLen], opacity: b * 0.18 };
      }
      case "Collide": {
        const half = Math.max(1, Math.floor(n / 2));
        const step = Math.floor(phase * 3.5) % (half * 2);
        const edge = step < half ? step : half * 2 - 1 - step;
        if (Math.abs(i - edge) <= 1) return { color: cols[0], opacity: b };
        if (Math.abs(i - (n - 1 - edge)) <= 1) return { color: cols[1 % cLen], opacity: b };
        return { color: "#1d2330", opacity: 0.16 };
      }
      case "Drift":
        return { color: samplePalette(cols, norm * 1.5 - phase * 0.08), opacity: b };
      case "Fade Melt":
        return {
          color: samplePalette(cols, norm * 2.2 - phase * 0.18),
          opacity: b * (0.78 + 0.22 * Math.sin(phase * 1.5 + norm * 6)),
        };
      case "Fade Shift": {
        const cycle = phase * 0.45;
        return {
          color: cols[Math.floor(cycle) % cLen],
          opacity: b * (0.15 + 0.85 * Math.sin((cycle % 1) * Math.PI)),
        };
      }
      case "Flame": {
        const flicker = 0.45 + 0.55 * pseudoHash(i * 13 + Math.floor(phase * 6));
        return { color: lerpHex("#FF4500", "#FFB833", pseudoHash(i * 7 + Math.floor(phase * 5))), opacity: b * flicker };
      }
      case "Lightning": {
        const seed = Math.floor(phase * 4);
        const center = Math.floor(pseudoHash(seed * 31) * n);
        if (pseudoHash(seed * 19) > 0.72 && Math.abs(i - center) <= 4) return { color: "#EAF4FF", opacity: 1 };
        return { color: "#111827", opacity: 0.18 };
      }
      case "Thunderstorm": {
        const seed = Math.floor(phase * 3.5);
        const center = Math.floor(pseudoHash(seed * 41) * n);
        if (pseudoHash(seed * 23) > 0.76 && Math.abs(i - center) <= 5) return { color: "#FFFFFF", opacity: 1 };
        return { color: "#1D4ED8", opacity: b * (0.25 + 0.25 * Math.sin(phase * 0.9 + norm * 5)) };
      }
      case "Morph":
        return { color: samplePalette(cols, phase * 0.12 + norm * 0.35), opacity: b };
      case "Pulse":
        return { color: cols[i % cLen], opacity: b * (0.18 + 0.82 * ((Math.sin(phase * 1.8) + 1) / 2)) };
      case "Shimmer":
        return { color: cols[i % cLen], opacity: b * (0.45 + 0.55 * ((Math.sin(phase * 4.5 + i * 2.3) + 1) / 2)) };
      case "Shuffle":
        return { color: cols[Math.floor(pseudoHash(Math.floor(phase * 1.4) * 97 + i * 17) * cLen)], opacity: b };
      case "Stacking": {
        const filled = Math.floor(phase * 1.2) % (n + 6);
        const bound = n - Math.min(n, filled);
        const runner = Math.floor(phase * 7) % Math.max(1, bound);
        if (i >= bound) return { color: cols[(n - 1 - i) % cLen], opacity: b };
        if (i === runner) return { color: cols[filled % cLen], opacity: b };
        return { color: "#1d2330", opacity: 0.16 };
      }
      case "Strobe": {
        const on = Math.floor(phase * 6) % 2 === 0;
        return on ? { color: cols[Math.floor(phase * 3) % cLen], opacity: b } : { color: "#1d2330", opacity: 0.12 };
      }
      case "Twinkle": {
        const tw = Math.pow((Math.sin(phase * 2.8 + pseudoHash(i * 11) * 20) + 1) / 2, 3);
        return { color: cols[i % cLen], opacity: b * (0.2 + 0.8 * tw) };
      }
      case "Wave": {
        const w = 0.25 + 0.75 * ((Math.sin(norm * Math.PI * 4 - phase * 2.0) + 1) / 2);
        return { color: samplePalette(cols, norm - phase * 0.1), opacity: b * w };
      }
      case "Wave Chase": {
        const w = Math.pow((Math.sin(norm * Math.PI * 6 - phase * 3.4) + 1) / 2, 2);
        return { color: cols[Math.floor((i + Math.floor(phase * 2)) / 2) % cLen], opacity: b * (0.18 + 0.82 * w) };
      }
      case "Vibe": {
        const swell = 0.55 + 0.45 * ((Math.sin(phase * 1.6 + norm * 7) + 1) / 2);
        return { color: samplePalette(cols, norm * 1.2 + Math.sin(phase * 0.35) * 0.5), opacity: b * swell };
      }
      default:
        return { color: cols[i % cLen], opacity: b };
    }
  }

  _getPuckVisual(idx, total, snap) {
    if (this._calibrationOpen) {
      const cursor = snap.calibration?.cursor || 1;
      if (idx < cursor) return { color: "#FFB463", opacity: 0.32, glow: false };
      if (idx === cursor) return { color: "#00FF00", opacity: 1, glow: true };
      return { color: "#1d2330", opacity: 0.25, glow: false };
    }
    if (!snap.power) return { color: "#1d2330", opacity: 0.28, glow: false };
    const override = this._perBulbOverrides[idx];
    if (override) {
      return override === "off"
        ? { color: "#1d2330", opacity: 0.2, glow: false }
        : { color: sanitizeColor(override), opacity: 1, glow: true };
    }
    const cols = this._palette.length ? this._palette : ["#FFFFFF"];
    const res = this._evaluateEffect(idx, total, cols, snap);
    return { ...res, glow: res.opacity > 0.25 && res.color !== "#1d2330" && res.color !== "#111827" };
  }

  _buildRooflineInnerHtml(snap) {
    const displayCount = Math.max(6, Math.min(60, snap.strandLength || 36));
    const pts = this._puckCoords(displayCount);
    const pathD = "M 16 82 L 216 82 L 320 24 L 424 82 L 624 82";
    const houseD = "M 24 84 L 216 84 L 320 26 L 424 84 L 616 84 L 616 114 L 24 114 Z";
    let halos = "";
    let pucks = "";
    for (const p of pts) {
      const { color, opacity, glow } = this._getPuckVisual(p.idx, displayCount, snap);
      if (glow) {
        halos += `<circle class="puck-halo" data-idx="${p.idx}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="9" fill="${color}" fill-opacity="${(opacity * 0.25).toFixed(2)}" />`;
      } else {
        halos += `<circle class="puck-halo" data-idx="${p.idx}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="9" fill="${color}" fill-opacity="0" />`;
      }
      pucks += `<circle class="puck-hit" data-idx="${p.idx}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4.8" fill="${color}" fill-opacity="${opacity.toFixed(2)}" stroke="rgba(255,255,255,0.28)" stroke-width="0.9"><title>Bulb #${p.idx}</title></circle>`;
    }
    return `
      <path d="${houseD}" fill="#0c1018" stroke="rgba(255,255,255,0.06)" stroke-width="1" />
      <path d="${pathD}" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
      ${halos}
      ${pucks}
    `;
  }

  _updateRooflineSvg(snap) {
    const svg = this.shadowRoot?.getElementById("roofline-svg");
    if (!svg) return;
    const displayCount = Math.max(6, Math.min(60, snap.strandLength || 36));
    const puckEls = svg.querySelectorAll(".puck-hit");
    const haloEls = svg.querySelectorAll(".puck-halo");
    if (puckEls.length !== displayCount || haloEls.length !== displayCount) {
      svg.innerHTML = this._buildRooflineInnerHtml(snap);
      svg.querySelectorAll(".puck-hit").forEach((el) => {
        el.addEventListener("click", () => this._handlePuckClick(Number(el.dataset.idx)));
      });
      return;
    }
    for (let i = 0; i < displayCount; i++) {
      const { color, opacity, glow } = this._getPuckVisual(i + 1, displayCount, snap);
      puckEls[i].setAttribute("fill", color);
      puckEls[i].setAttribute("fill-opacity", opacity.toFixed(2));
      haloEls[i].setAttribute("fill", color);
      haloEls[i].setAttribute("fill-opacity", glow ? (opacity * 0.25).toFixed(2) : "0");
    }
  }

  _handlePuckClick(index) {
    if (this._calibrationOpen) return;
    if (this._paintMode) {
      this._perBulbOverrides[index] = this._paintColor;
    } else {
      this._perBulbOverrides[index] = this._perBulbOverrides[index] === "off" ? this._paintColor : "off";
    }
    const frames = Object.entries(this._perBulbOverrides).map(([idx, hex]) => {
      if (hex === "off") return { index: Number(idx), r: 0, g: 0, b: 0, brightness: 0 };
      const [r, g, b] = hexToRgb(hex);
      return { index: Number(idx), r, g, b, brightness: 100 };
    });
    if (frames.length > 0) {
      this._callService("enbrighten_local", "set_per_bulb_frame", {
        entity_id: this._config.entity,
        frames,
      });
    }
    this._render();
  }

  _applyZoneQuickSelect(zoneKey) {
    this._activeZoneFilter = zoneKey;
    const snap = this._snapshot();
    let mask = null;
    if (zoneKey === "peaks" && Array.isArray(snap.zones.peaks)) {
      mask = snap.zones.peaks;
    } else if (zoneKey === "corners" && Array.isArray(snap.zones.corners)) {
      mask = snap.zones.corners;
    }
    this._callService("enbrighten_local", "set_hardware_scene", {
      entity_id: this._config.entity,
      effect: HARDWARE_EFFECTS.includes(snap.effect) ? snap.effect : "Solid",
      colors: this._palette,
      speed: snap.speed,
      brightness: snap.brightness,
      ...(mask ? { bulb_mask: mask } : {}),
    });
    this._render();
  }

  _render() {
    if (!this.shadowRoot) return;
    const prevScenesScroll = this.shadowRoot.querySelector(".scenes-grid")?.scrollTop || 0;
    const prevCatScroll = this.shadowRoot.querySelector(".cat-strip")?.scrollLeft || 0;
    const snap = this._snapshot();
    const allScenes = Object.values(snap.scenes || FALLBACK_SCENES);
    const categories = ["All", "Architectural", "Holidays", "Seasons", "Celebration", "Custom"];
    const filteredScenes = allScenes.filter((sc) => {
      if (this._sceneCategory === "All") return true;
      const cat = sc.category || "Custom";
      return cat === this._sceneCategory;
    });

    const zoneLabelsHtml = Object.entries(snap.zones || {})
      .map(([name, indices]) => `<span class="zone-item"><strong>${escapeHtml(name)}</strong> (${Number(indices.length) || 0})</span>`)
      .join("");

    const catTabsHtml = categories
      .map(
        (cat) =>
          `<button class="cat-tab ${this._sceneCategory === cat ? "active" : ""}" data-cat="${cat}">${cat}</button>`
      )
      .join("");

    const scenesHtml = filteredScenes
      .map((sc) => {
        const isActive = snap.activeScene === sc.name;
        const safeName = escapeHtml(sc.name);
        const detail = sc.kelvin ? `${Number(sc.kelvin)}K` : `${escapeHtml(sc.effect || "Custom")} · ${Number(sc.speed ?? 0)}%`;
        const pucks = (sc.colors || ["#FFFFFF"])
          .slice(0, 6)
          .map((c) => {
            const safe = sanitizeColor(c);
            return `<span class="scene-puck" style="background:${safe};box-shadow:0 0 6px ${safe}88;"></span>`;
          })
          .join("");
        return `
          <div class="scene-tile ${isActive ? "active" : ""}" data-scene="${safeName}" role="button" tabindex="0">
            <div class="scene-tile-top">
              <span class="scene-pucks">${pucks}</span>
              <button class="scene-edit-btn" data-edit-scene="${safeName}" title="Edit, rename, or delete scene" aria-label="Edit ${safeName}">✎</button>
            </div>
            <span class="scene-name">${safeName}</span>
            <span class="scene-meta">${detail}</span>
          </div>
        `;
      })
      .join("");

    const effectsHtml = HARDWARE_EFFECTS.map(
      (fx) => `
        <button class="effect-option ${snap.effect === fx ? "active" : ""}" data-fx="${fx}">
          <svg class="fx-icon" viewBox="0 0 24 24" aria-hidden="true">${EFFECT_ICONS[fx] || EFFECT_ICONS.Solid}</svg>
          <span>${fx}</span>
        </button>`
    ).join("");

    const kelvinHtml = KELVIN_PRESETS.map(
      (k) => `<button class="kelvin-stop ${snap.kelvin === k ? "active" : ""}" data-kelvin="${k}">${k}K</button>`
    ).join("");

    const paletteHtml = this._palette
      .map((hex, idx) => {
        const safeHex = sanitizeColor(hex);
        return `
          <div class="palette-stop">
            <input type="color" class="color-input" data-stop="${idx}" value="${safeHex}" />
            <span class="stop-hex">${safeHex}</span>
            ${idx > 0 ? `<button class="mini-btn" data-move="${idx}:-1" title="Move Left">◀</button>` : ""}
            ${idx < this._palette.length - 1 ? `<button class="mini-btn" data-move="${idx}:1" title="Move Right">▶</button>` : ""}
            ${this._palette.length > 1 ? `<button class="mini-btn danger" data-remove="${idx}" title="Remove">✕</button>` : ""}
          </div>`;
      })
      .join("");

    const activeDesc = escapeHtml(EFFECT_DESCRIPTIONS[snap.effect] || "");

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          touch-action: pan-y;
          -webkit-tap-highlight-color: transparent;
          font-family: var(--paper-font-body1_-_font-family, var(--ha-font-family-body, system-ui, -apple-system, sans-serif));
          font-variant-numeric: tabular-nums;
          --eb-card-bg: var(--ha-card-background, var(--card-background-color, #ffffff));
          --eb-well-bg: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
          --eb-text: var(--primary-text-color, #212121);
          --eb-text-sec: var(--secondary-text-color, #727272);
          --eb-divider: var(--divider-color, rgba(127, 127, 127, 0.2));
          --eb-primary: var(--primary-color, #03a9f4);
          --eb-light-on: var(--state-light-active-color, var(--amber-color, #ffc107));
          --eb-radius: var(--ha-card-border-radius, 12px);
        }
        ha-card {
          background: var(--eb-card-bg);
          color: var(--eb-text);
          border-radius: var(--eb-radius);
          overflow: hidden;
        }
        .header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          padding: 16px 16px 12px;
        }
        .header-left {
          display: flex;
          align-items: center;
          gap: 12px;
          min-width: 0;
        }
        /* Standard Home Assistant Light Button (Top Left) */
        .ha-light-btn {
          width: 42px;
          height: 42px;
          border-radius: 50%;
          border: none;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          flex-shrink: 0;
          background: var(--eb-well-bg);
          color: var(--eb-text-sec);
          transition: background-color 180ms ease, color 180ms ease, box-shadow 180ms ease, transform 120ms ease;
        }
        .ha-light-btn.on {
          background: color-mix(in srgb, var(--eb-light-on) 22%, transparent);
          color: var(--eb-light-on);
          box-shadow: 0 0 0 1px color-mix(in srgb, var(--eb-light-on) 45%, transparent) inset;
        }
        .ha-light-btn:active { transform: scale(0.95); }
        .ha-light-btn svg { width: 22px; height: 22px; }
        .title-wrap { min-width: 0; }
        .title {
          font-size: 1rem;
          font-weight: 600;
          color: var(--eb-text);
          margin: 0;
          line-height: 1.25;
        }
        .status-line {
          font-size: 0.8125rem;
          color: var(--eb-text-sec);
          display: flex;
          align-items: center;
          gap: 6px;
          margin-top: 2px;
        }
        .status-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: ${snap.connected ? "var(--success-color, #4caf50)" : "var(--error-color, #db4437)"};
          flex-shrink: 0;
        }
        button, .puck-hit { touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
        .btn {
          border: 1px solid var(--eb-divider);
          background: transparent;
          color: var(--eb-text);
          padding: 7px 12px;
          border-radius: 10px;
          cursor: pointer;
          font-size: 0.8125rem;
          font-weight: 500;
          font-family: inherit;
          transition: background-color 150ms ease, border-color 150ms ease;
        }
        .btn:hover { background: var(--eb-well-bg); }
        .btn.primary {
          background: var(--eb-primary);
          border-color: var(--eb-primary);
          color: var(--text-primary-color, #ffffff);
          font-weight: 600;
        }
        .roofline-stage {
          margin: 0 16px 14px;
          border-radius: 12px;
          background: linear-gradient(180deg, #0d121d 0%, #141b2b 65%, #0c1018 100%);
          border: 1px solid var(--eb-divider);
          padding: 12px 14px 10px;
        }
        .roofline-svg { display: block; width: 100%; height: auto; }
        .puck-hit { cursor: pointer; transition: transform 120ms ease; transform-box: fill-box; transform-origin: center; }
        .puck-hit:hover { transform: scale(1.35); }
        .roofline-footer {
          margin-top: 8px;
          padding-top: 8px;
          border-top: 1px solid rgba(255,255,255,0.08);
          display: flex;
          justify-content: space-between;
          flex-wrap: wrap;
          gap: 8px;
          font-size: 0.8125rem;
          color: #a6b2c6;
        }
        .zone-item strong { color: #f1f5f9; font-weight: 500; }
        .section { padding: 0 16px 14px; }
        .section-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 10px;
        }
        .section-title { font-size: 0.875rem; font-weight: 600; color: var(--eb-text); margin: 0; }
        .cat-strip {
          display: flex;
          gap: 6px;
          overflow-x: auto;
          padding-bottom: 8px;
          margin-bottom: 6px;
        }
        .cat-tab {
          border: 1px solid var(--eb-divider);
          background: transparent;
          color: var(--eb-text-sec);
          border-radius: 999px;
          padding: 4px 11px;
          font-size: 0.8125rem;
          font-weight: 500;
          cursor: pointer;
          white-space: nowrap;
          font-family: inherit;
        }
        .cat-tab.active {
          background: var(--eb-primary);
          border-color: var(--eb-primary);
          color: var(--text-primary-color, #ffffff);
        }
        .scenes-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(136px, 1fr));
          gap: 8px;
          max-height: 270px;
          overflow-y: auto;
        }
        .scene-tile {
          position: relative;
          display: flex;
          flex-direction: column;
          gap: 6px;
          padding: 10px;
          border-radius: 10px;
          border: 1px solid var(--eb-divider);
          background: var(--eb-well-bg);
          color: var(--eb-text);
          cursor: pointer;
          text-align: left;
          font-family: inherit;
          box-sizing: border-box;
          transition: border-color 150ms ease, background-color 150ms ease;
        }
        .scene-tile-top {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 6px;
        }
        .scene-edit-btn {
          border: none;
          background: transparent;
          color: var(--eb-text-sec);
          cursor: pointer;
          padding: 2px 5px;
          border-radius: 6px;
          font-size: 0.85rem;
          line-height: 1;
          flex-shrink: 0;
        }
        .scene-edit-btn:hover {
          background: var(--eb-divider);
          color: var(--eb-text);
        }
        .scene-tile.active {
          border-color: var(--eb-primary);
          box-shadow: 0 0 0 1px var(--eb-primary) inset;
        }
        .scene-pucks { display: flex; gap: 5px; flex-wrap: wrap; }
        .scene-puck { width: 12px; height: 12px; border-radius: 50%; border: 1px solid rgba(127,127,127,0.4); }
        .scene-name { font-size: 0.875rem; font-weight: 600; line-height: 1.2; }
        .scene-meta { font-size: 0.8125rem; color: var(--eb-text-sec); line-height: 1.2; }
        .accordion-group { border-top: 1px solid var(--eb-divider); }
        .accordion { border-bottom: 1px solid var(--eb-divider); }
        .accordion:last-child { border-bottom: none; }
        .acc-trigger {
          width: 100%;
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 13px 16px;
          background: transparent;
          border: none;
          color: var(--eb-text);
          font-weight: 600;
          font-size: 0.875rem;
          cursor: pointer;
          font-family: inherit;
        }
        .acc-body { padding: 0 16px 14px; }
        .row { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 10px 0; flex-wrap: wrap; }
        .row label { min-width: 130px; font-size: 0.875rem; color: var(--eb-text-sec); display: flex; justify-content: space-between; gap: 8px; }
        .row label strong { color: var(--eb-text); font-weight: 600; }
        input[type="range"] { flex: 1; min-width: 150px; accent-color: var(--eb-primary); cursor: pointer; }
        .segmented {
          display: inline-flex;
          background: var(--eb-well-bg);
          border: 1px solid var(--eb-divider);
          border-radius: 10px;
          padding: 3px;
          gap: 2px;
        }
        .segmented button {
          border: none;
          background: transparent;
          color: var(--eb-text-sec);
          font-size: 0.8125rem;
          font-weight: 500;
          padding: 6px 11px;
          border-radius: 7px;
          cursor: pointer;
          font-family: inherit;
        }
        .segmented button.active {
          background: var(--eb-card-bg);
          color: var(--eb-text);
          box-shadow: 0 1px 2px rgba(0,0,0,0.18);
        }
        .effect-desc {
          font-size: 0.8125rem;
          color: var(--eb-text-sec);
          background: var(--eb-well-bg);
          border-radius: 8px;
          padding: 8px 10px;
          margin: 8px 0 10px;
        }
        .effects-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(112px, 1fr)); gap: 6px; }
        .effect-option {
          display: flex;
          align-items: center;
          gap: 7px;
          padding: 7px 9px;
          border-radius: 8px;
          border: 1px solid transparent;
          background: var(--eb-well-bg);
          color: var(--eb-text-sec);
          cursor: pointer;
          font-size: 0.8125rem;
          font-weight: 500;
          font-family: inherit;
          text-align: left;
        }
        .effect-option.active {
          border-color: var(--eb-primary);
          background: color-mix(in srgb, var(--eb-primary) 15%, transparent);
          color: var(--eb-text);
          font-weight: 600;
        }
        .fx-icon { width: 16px; height: 16px; flex-shrink: 0; }
        .kelvin-bar {
          display: grid;
          grid-template-columns: repeat(6, 1fr);
          border-radius: 10px;
          overflow: hidden;
          border: 1px solid var(--eb-divider);
          background: linear-gradient(90deg, #ff9329 0%, #ffb463 22%, #ffcb8e 42%, #ffe3c2 62%, #fff3e6 82%, #e8f1ff 100%);
          margin: 8px 0 12px;
        }
        .kelvin-stop { border: none; background: transparent; color: #1a1612; font-size: 0.8125rem; font-weight: 600; padding: 9px 4px; cursor: pointer; font-family: inherit; }
        .kelvin-stop.active { box-shadow: 0 0 0 2px #1a1612 inset; }
        .palette-list { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
        .palette-stop { display: inline-flex; align-items: center; gap: 6px; padding: 4px 8px; border-radius: 8px; background: var(--eb-well-bg); border: 1px solid var(--eb-divider); }
        .color-input { width: 24px; height: 24px; border: none; background: transparent; cursor: pointer; }
        .stop-hex { font-size: 0.8125rem; color: var(--eb-text-sec); }
        .mini-btn { border: none; background: transparent; color: var(--eb-text-sec); cursor: pointer; padding: 2px 5px; font-size: 0.8125rem; }
        .mini-btn.danger { color: var(--error-color, #db4437); }
        .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.65); display: flex; align-items: center; justify-content: center; z-index: 999; padding: 16px; }
        .modal { background: var(--eb-card-bg); color: var(--eb-text); border: 1px solid var(--eb-divider); border-radius: 16px; padding: 20px; max-width: 440px; width: 100%; }
        .modal h3 { margin: 0 0 8px; font-size: 1rem; }
        .modal p { font-size: 0.875rem; color: var(--eb-text-sec); line-height: 1.45; }
        .step-row { display: flex; gap: 8px; justify-content: center; margin: 14px 0; flex-wrap: wrap; }
        .cursor-readout { font-size: 1.75rem; font-weight: 700; text-align: center; color: #22c55e; margin: 10px 0; }
      </style>

      <ha-card>
        <!-- 1. Header with Top-Left Standard HA Light Button -->
        <div class="header">
          <div class="header-left">
            <button class="ha-light-btn ${snap.power ? "on" : ""}" id="btn-power" aria-label="Toggle light power" title="Toggle power">
              <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M12 2a7 7 0 0 0-4 12.74V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.26A7 7 0 0 0 12 2zm-2 18a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1v-1h-4v1z"/>
              </svg>
            </button>
            <div class="title-wrap">
              <h1 class="title">${escapeHtml(this._config.title)}</h1>
              <div class="status-line">
                <span class="status-dot"></span>
                <span>${snap.power ? `${escapeHtml(snap.activeScene || snap.effect)} · ${snap.brightness}%` : "Off"}</span>
              </div>
            </div>
          </div>
          <button class="btn" id="btn-calibrate">Calibrate strand</button>
        </div>

        <!-- 2. Roofline Preview (Pucks Only, No Cones) -->
        <div class="roofline-stage">
          <svg class="roofline-svg" id="roofline-svg" viewBox="0 0 640 120" aria-label="Interactive roofline LED preview">
            ${this._buildRooflineInnerHtml(snap)}
          </svg>
          <div class="roofline-footer">
            <span>${zoneLabelsHtml || `${snap.strandLength} pucks active`}</span>
            <span>Click any puck to toggle or paint</span>
          </div>
        </div>

        <!-- 3. Scenes Grid (Front & Center) -->
        <div class="section">
          <div class="section-head">
            <h2 class="section-title">Scenes</h2>
            <button class="btn" id="btn-save-scene">Save current</button>
          </div>
          <div class="cat-strip">${catTabsHtml}</div>
          <div class="scenes-grid">${scenesHtml}</div>
        </div>

        <!-- 4. Hairline Tuning Accordions (No Summary Text) -->
        <div class="accordion-group">
          <div class="accordion">
            <button class="acc-trigger" data-acc="speed">
              <span>Speed &amp; dimming</span>
              <span>${this._openSections.has("speed") ? "▾" : "▸"}</span>
            </button>
            ${
              this._openSections.has("speed")
                ? `<div class="acc-body">
                    <div class="row">
                      <label><span>Dimming</span><strong>${snap.brightness}%</strong></label>
                      <input id="slider-dim" type="range" min="1" max="100" value="${snap.brightness}" />
                    </div>
                    <div class="row">
                      <label><span>Motion speed</span><strong>${snap.speed}%</strong></label>
                      <input id="slider-speed" type="range" min="0" max="100" value="${snap.speed}" />
                    </div>
                  </div>`
                : ""
            }
          </div>

          <div class="accordion">
            <button class="acc-trigger" data-acc="effects">
              <span>Effects &amp; static patterns</span>
              <span>${this._openSections.has("effects") ? "▾" : "▸"}</span>
            </button>
            ${
              this._openSections.has("effects")
                ? `<div class="acc-body">
                    <div class="row">
                      <label>Static strand pattern</label>
                      <div class="segmented">
                        <button class="${snap.effect === "Alternating" ? "active" : ""}" id="btn-alternating">Alternating</button>
                        <button class="${snap.effect === "Color Blocks" ? "active" : ""}" id="btn-color-blocks">Color Blocks</button>
                      </div>
                    </div>
                    <div class="row">
                      <label>Pucks per block</label>
                      <div class="segmented">
                        <button class="${snap.blockSize === 1 ? "active" : ""}" data-block="1">1</button>
                        <button class="${snap.blockSize === 2 ? "active" : ""}" data-block="2" ${this._palette.length > 3 ? "disabled title='Max 3 colors for 2-puck blocks'" : ""}>2</button>
                        <button class="${snap.blockSize === 3 ? "active" : ""}" data-block="3" ${this._palette.length > 2 ? "disabled title='Max 2 colors for 3-puck blocks'" : ""}>3</button>
                        <button class="${snap.blockSize === 4 ? "active" : ""}" data-block="4">4</button>
                      </div>
                    </div>
                    ${activeDesc ? `<div class="effect-desc">${activeDesc}</div>` : ""}
                    <div class="effects-grid">${effectsHtml}</div>
                  </div>`
                : ""
            }
          </div>

          <div class="accordion">
            <button class="acc-trigger" data-acc="colors">
              <span>Color palette &amp; Kelvin presets</span>
              <span>${this._openSections.has("colors") ? "▾" : "▸"}</span>
            </button>
            ${
              this._openSections.has("colors")
                ? `<div class="acc-body">
                    <div class="kelvin-bar">${kelvinHtml}</div>
                    <div class="palette-list">${paletteHtml}</div>
                    <div class="row" style="justify-content:flex-start;">
                      ${this._palette.length < 6 ? `<button class="btn" id="btn-add-stop">Add color stop</button>` : ""}
                      <button class="btn primary" id="btn-apply-palette">Apply palette</button>
                    </div>
                  </div>`
                : ""
            }
          </div>

          <div class="accordion">
            <button class="acc-trigger" data-acc="zones">
              <span>Per-bulb &amp; roof zone programming</span>
              <span>${this._openSections.has("zones") ? "▾" : "▸"}</span>
            </button>
            ${
              this._openSections.has("zones")
                ? `<div class="acc-body">
                    <div class="row">
                      <label>Active roof zone</label>
                      <div class="segmented">
                        <button class="${this._activeZoneFilter === "all" ? "active" : ""}" data-zone="all">All eaves</button>
                        <button class="${this._activeZoneFilter === "peaks" ? "active" : ""}" data-zone="peaks">Peaks only</button>
                        <button class="${this._activeZoneFilter === "corners" ? "active" : ""}" data-zone="corners">Corners only</button>
                      </div>
                    </div>
                    <div class="row">
                      <label>Puck click action</label>
                      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                        <div class="segmented">
                          <button class="${!this._paintMode ? "active" : ""}" id="btn-mode-toggle">Toggle</button>
                          <button class="${this._paintMode ? "active" : ""}" id="btn-mode-paint">Paint</button>
                        </div>
                        <input type="color" id="input-paint-color" value="${sanitizeColor(this._paintColor)}" style="width:28px;height:28px;border:none;background:transparent;cursor:pointer;" />
                        <button class="btn" id="btn-clear-pucks">Clear overrides</button>
                      </div>
                    </div>
                  </div>`
                : ""
            }
          </div>
        </div>
      </ha-card>

      ${
        this._calibrationOpen
          ? `<div class="modal-backdrop">
              <div class="modal">
                <h3>End-of-Strand Calibration Wizard</h3>
                <p>Strand length is temporarily set to 150. Bulbs 1 through cursor-1 glow dim 2700K white; the cursor puck glows bright green (#00FF00). Step until green sits on your final physical puck.</p>
                <div class="cursor-readout">Bulb #${Number(snap.calibration?.cursor || 1)}</div>
                <div class="step-row">
                  <button class="btn" data-step="-10">-10</button>
                  <button class="btn" data-step="-1">-1</button>
                  <button class="btn" data-step="1">+1</button>
                  <button class="btn" data-step="10">+10</button>
                </div>
                <div class="step-row">
                  <button class="btn" data-landmark="peaks">Tag peak</button>
                  <button class="btn" data-landmark="corners">Tag corner</button>
                </div>
                <div class="step-row" style="justify-content:flex-end;">
                  <button class="btn" id="btn-cal-cancel">Cancel</button>
                  <button class="btn primary" id="btn-cal-commit">Lock strand length</button>
                </div>
              </div>
            </div>`
          : ""
      }

      ${
        this._saveModalOpen
          ? `<div class="modal-backdrop">
              <div class="modal">
                <h3>Save current scene</h3>
                <p>Snapshot the active mode, palette, speed, dimming, and block size into your scenes grid.</p>
                <div style="display:flex;flex-direction:column;gap:10px;margin-bottom:14px;">
                  <input id="input-scene-name" type="text" placeholder="e.g. Autumn Porch" style="width:100%;padding:9px 11px;border-radius:8px;border:1px solid var(--eb-divider);background:var(--eb-well-bg);color:var(--eb-text);font-family:inherit;box-sizing:border-box;" />
                  <select id="select-scene-cat" style="width:100%;padding:9px 11px;border-radius:8px;border:1px solid var(--eb-divider);background:var(--eb-well-bg);color:var(--eb-text);font-family:inherit;box-sizing:border-box;">
                    <option value="Custom">Category: Custom</option>
                    <option value="Architectural">Category: Architectural</option>
                    <option value="Holidays">Category: Holidays</option>
                    <option value="Seasons">Category: Seasons</option>
                    <option value="Celebration">Category: Celebration</option>
                  </select>
                </div>
                <div class="step-row" style="justify-content:flex-end;">
                  <button class="btn" id="btn-save-cancel">Cancel</button>
                  <button class="btn primary" id="btn-save-confirm">Save scene</button>
                </div>
              </div>
            </div>`
          : ""
      }

      ${
        this._editSceneName && snap.scenes?.[this._editSceneName]
          ? (() => {
              const sc = snap.scenes[this._editSceneName];
              const curCat = sc.category || "Custom";
              const catOpts = ["Architectural", "Holidays", "Seasons", "Celebration", "Custom"]
                .map((c) => `<option value="${c}" ${curCat === c ? "selected" : ""}>Category: ${c}</option>`)
                .join("");
              return `<div class="modal-backdrop">
                <div class="modal">
                  <h3>Edit scene</h3>
                  <div style="display:flex;flex-direction:column;gap:10px;margin:12px 0 14px;">
                    <input id="edit-scene-name" type="text" value="${escapeHtml(sc.name)}" style="width:100%;padding:9px 11px;border-radius:8px;border:1px solid var(--eb-divider);background:var(--eb-well-bg);color:var(--eb-text);font-family:inherit;box-sizing:border-box;" />
                    <select id="edit-scene-cat" style="width:100%;padding:9px 11px;border-radius:8px;border:1px solid var(--eb-divider);background:var(--eb-well-bg);color:var(--eb-text);font-family:inherit;box-sizing:border-box;">
                      ${catOpts}
                    </select>
                    <label style="display:flex;align-items:center;gap:8px;font-size:0.875rem;color:var(--eb-text-sec);cursor:pointer;">
                      <input type="checkbox" id="edit-use-current" />
                      <span>Overwrite colors, effect &amp; speed with current lights</span>
                    </label>
                  </div>
                  <div class="step-row" style="justify-content:space-between;align-items:center;">
                    <button class="btn" id="btn-edit-delete" style="color:var(--error-color,#db4437);border-color:var(--error-color,#db4437);">
                      ${this._confirmDeleteScene ? "Confirm delete?" : "Delete"}
                    </button>
                    <div style="display:flex;gap:8px;">
                      <button class="btn" id="btn-edit-cancel">Cancel</button>
                      <button class="btn primary" id="btn-edit-save">Save</button>
                    </div>
                  </div>
                </div>
              </div>`;
            })()
          : ""
      }
    `;

    this._bindEvents(snap);
    const gridEl = this.shadowRoot.querySelector(".scenes-grid");
    if (gridEl && prevScenesScroll) gridEl.scrollTop = prevScenesScroll;
    const catEl = this.shadowRoot.querySelector(".cat-strip");
    if (catEl && prevCatScroll) catEl.scrollLeft = prevCatScroll;
  }

  _bindEvents(snap) {
    const root = this.shadowRoot;
    root.getElementById("btn-power")?.addEventListener("click", () => {
      this._callService("light", snap.power ? "turn_off" : "turn_on", {
        entity_id: snap.ids.light,
      });
    });

    root.getElementById("btn-calibrate")?.addEventListener("click", () => {
      this._calibrationOpen = true;
      this._callService("enbrighten_local", "start_calibration", {});
      this._render();
    });

    root.getElementById("btn-save-scene")?.addEventListener("click", () => {
      this._saveModalOpen = true;
      this._render();
    });

    root.querySelectorAll(".puck-hit").forEach((el) => {
      el.addEventListener("click", () => this._handlePuckClick(Number(el.dataset.idx)));
    });

    root.querySelectorAll(".cat-tab").forEach((el) => {
      el.addEventListener("click", () => {
        this._sceneCategory = el.dataset.cat;
        this._render();
      });
    });

    root.querySelectorAll(".scene-tile").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("select", "select_option", {
          entity_id: snap.ids.scene,
          option: el.dataset.scene,
        });
      });
    });

    root.querySelectorAll(".acc-trigger").forEach((el) => {
      el.addEventListener("click", () => this._toggleSection(el.dataset.acc));
    });

    const bindSlider = (id, onCommit) => {
      const el = root.getElementById(id);
      if (!el) return;
      const startDrag = () => { this._isDragging = true; };
      const endDrag = () => {
        this._isDragging = false;
        if (this._pendingRender) {
          this._pendingRender = false;
          this._render();
        }
      };
      el.addEventListener("pointerdown", startDrag);
      el.addEventListener("touchstart", startDrag, { passive: true });
      el.addEventListener("input", (e) => {
        const strong = el.closest(".row")?.querySelector("label strong");
        if (strong) {
          strong.textContent = id === "slider-block" ? String(e.target.value) : `${e.target.value}%`;
        }
      });
      el.addEventListener("change", (e) => {
        onCommit(Number(e.target.value));
        endDrag();
      });
      el.addEventListener("pointercancel", endDrag);
    };

    bindSlider("slider-dim", (pct) => {
      this._callService("light", "turn_on", {
        entity_id: snap.ids.light,
        brightness: Math.round((pct / 100) * 255),
      });
    });

    bindSlider("slider-speed", (val) => {
      this._callService("number", "set_value", {
        entity_id: snap.ids.speed,
        value: val,
      });
    });

    root.getElementById("btn-alternating")?.addEventListener("click", () => {
      this._callService("enbrighten_local", "set_static_block_pattern", {
        entity_id: snap.ids.light,
        colors: this._palette,
        block_size: 1,
        brightness: snap.brightness,
      });
    });

    root.getElementById("btn-color-blocks")?.addEventListener("click", () => {
      this._callService("enbrighten_local", "set_static_block_pattern", {
        entity_id: snap.ids.light,
        colors: this._palette,
        block_size: snap.blockSize >= 2 ? snap.blockSize : 4,
        brightness: snap.brightness,
      });
    });

    root.querySelectorAll("[data-block]").forEach((el) => {
      el.addEventListener("click", () => {
        const size = Number(el.dataset.block);
        this._callService("enbrighten_local", "set_static_block_pattern", {
          entity_id: snap.ids.light,
          colors: this._palette,
          block_size: size,
          brightness: snap.brightness,
        });
      });
    });

    root.querySelectorAll("[data-fx]").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("enbrighten_local", "set_hardware_scene", {
          entity_id: snap.ids.light,
          effect: el.dataset.fx,
          colors: this._palette,
          speed: snap.speed,
          brightness: snap.brightness,
        });
      });
    });

    root.querySelectorAll("[data-kelvin]").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("light", "turn_on", {
          entity_id: snap.ids.light,
          color_temp_kelvin: Number(el.dataset.kelvin),
        });
      });
    });

    root.querySelectorAll(".color-input").forEach((el) => {
      el.addEventListener("change", (e) => {
        this._editingPalette = true;
        this._palette[Number(el.dataset.stop)] = sanitizeColor(e.target.value).toUpperCase();
        this._render();
      });
    });

    root.querySelectorAll("[data-move]").forEach((el) => {
      el.addEventListener("click", () => {
        const [idxStr, dirStr] = el.dataset.move.split(":");
        const idx = Number(idxStr);
        const target = idx + Number(dirStr);
        const copy = [...this._palette];
        [copy[idx], copy[target]] = [copy[target], copy[idx]];
        this._palette = copy;
        this._render();
      });
    });

    root.querySelectorAll("[data-remove]").forEach((el) => {
      el.addEventListener("click", () => {
        this._palette.splice(Number(el.dataset.remove), 1);
        this._render();
      });
    });

    root.getElementById("btn-add-stop")?.addEventListener("click", () => {
      if (this._palette.length < 6) {
        this._palette.push("#FFFFFF");
        this._render();
      }
    });

    root.getElementById("btn-apply-palette")?.addEventListener("click", () => {
      this._editingPalette = false;
      this._callService("enbrighten_local", "set_hardware_scene", {
        entity_id: this._config.entity,
        effect: HARDWARE_EFFECTS.includes(snap.effect) ? snap.effect : "Solid",
        colors: this._palette,
        speed: snap.speed,
        brightness: snap.brightness,
      });
    });

    root.querySelectorAll("[data-zone]").forEach((el) => {
      el.addEventListener("click", () => this._applyZoneQuickSelect(el.dataset.zone));
    });

    root.getElementById("input-paint-color")?.addEventListener("change", (e) => {
      this._paintColor = sanitizeColor(e.target.value).toUpperCase();
    });

    root.getElementById("btn-mode-toggle")?.addEventListener("click", () => {
      this._paintMode = false;
      this._render();
    });

    root.getElementById("btn-mode-paint")?.addEventListener("click", () => {
      this._paintMode = true;
      this._render();
    });

    root.getElementById("btn-clear-pucks")?.addEventListener("click", () => {
      this._perBulbOverrides = {};
      this._render();
    });

    root.querySelectorAll("[data-step]").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("enbrighten_local", "step_calibration", {
          delta: Number(el.dataset.step),
        });
      });
    });

    root.querySelectorAll("[data-landmark]").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("enbrighten_local", "step_calibration", {
          tag_landmark: el.dataset.landmark,
        });
      });
    });

    root.getElementById("btn-cal-cancel")?.addEventListener("click", () => {
      this._calibrationOpen = false;
      this._callService("enbrighten_local", "cancel_calibration", {});
      this._render();
    });

    root.getElementById("btn-cal-commit")?.addEventListener("click", () => {
      this._calibrationOpen = false;
      this._callService("enbrighten_local", "commit_calibration", {});
      this._render();
    });

    root.querySelectorAll(".scene-edit-btn").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.stopPropagation();
        this._editSceneName = el.dataset.editScene;
        this._confirmDeleteScene = false;
        this._render();
      });
    });

    root.getElementById("btn-save-cancel")?.addEventListener("click", () => {
      this._saveModalOpen = false;
      this._pendingRender = false;
      this._render();
    });

    root.getElementById("btn-save-confirm")?.addEventListener("click", () => {
      const input = root.getElementById("input-scene-name");
      const catSel = root.getElementById("select-scene-cat");
      const name = input?.value?.trim();
      const category = catSel?.value || "Custom";
      if (name) {
        this._callService("enbrighten_local", "save_scene", { name, category });
      }
      this._saveModalOpen = false;
      this._pendingRender = false;
      this._render();
    });

    root.getElementById("btn-edit-cancel")?.addEventListener("click", () => {
      this._editSceneName = null;
      this._confirmDeleteScene = false;
      this._pendingRender = false;
      this._render();
    });

    root.getElementById("btn-edit-delete")?.addEventListener("click", () => {
      if (!this._confirmDeleteScene) {
        this._confirmDeleteScene = true;
        this._render();
        return;
      }
      const target = this._editSceneName;
      this._editSceneName = null;
      this._confirmDeleteScene = false;
      this._pendingRender = false;
      if (target) {
        this._callService("enbrighten_local", "delete_scene", { name: target });
      }
      this._render();
    });

    root.getElementById("btn-edit-save")?.addEventListener("click", () => {
      const oldName = this._editSceneName;
      const newName = root.getElementById("edit-scene-name")?.value?.trim();
      const category = root.getElementById("edit-scene-cat")?.value || "Custom";
      const useCurrent = Boolean(root.getElementById("edit-use-current")?.checked);
      this._editSceneName = null;
      this._confirmDeleteScene = false;
      this._pendingRender = false;
      if (oldName && newName) {
        this._callService("enbrighten_local", "update_scene", {
          old_name: oldName,
          new_name: newName,
          category,
          use_current: useCurrent,
        });
      }
      this._render();
    });
  }
}

customElements.define("enbrighten-studio-card", EnbrightenStudioCard);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "enbrighten-studio-card",
  name: "Enbrighten Eternity Studio Card",
  description: "Zero-cloud scenes-first controller, roofline preview, and strand calibration studio.",
});
