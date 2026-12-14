/**
 * Enbrighten Eternity Studio Card (Zero-Cloud Self-Contained ES Module)
 * Custom Lovelace card for Enbrighten Eternity Eave Lights.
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

const KELVIN_PRESETS = [2200, 2700, 3000, 4000, 5000, 6000];

const DEFAULT_SCENES = {
  Seahawks: {
    name: "Seahawks",
    effect: "Color Blocks",
    colors: ["#002244", "#69BE28", "#A5ACAF"],
    speed: 0,
    brightness: 90,
    block_size: 3,
  },
  "Candy Cane": {
    name: "Candy Cane",
    effect: "Alternating",
    colors: ["#FF0000", "#FFFFFF"],
    speed: 0,
    brightness: 85,
    block_size: 2,
  },
  "Blue Icicle": {
    name: "Blue Icicle",
    effect: "Shimmer",
    colors: ["#0077FF", "#66D9FF", "#E6F7FF"],
    speed: 35,
    brightness: 80,
    block_size: 1,
  },
  "Safeguard 2700K": {
    name: "Safeguard 2700K",
    effect: "Solid (2700K)",
    colors: ["#FFAA44"],
    speed: 0,
    brightness: 70,
    block_size: 1,
  },
  "Security Peaks": {
    name: "Security Peaks",
    effect: "Peaks Only (3000K)",
    colors: ["#FFE4B5"],
    speed: 0,
    brightness: 100,
    block_size: 1,
  },
  "Mardi Gras": {
    name: "Mardi Gras",
    effect: "Wave Chase",
    colors: ["#461D7C", "#FDD023", "#00843D"],
    speed: 50,
    brightness: 90,
    block_size: 2,
  },
  Pride: {
    name: "Pride",
    effect: "Morph",
    colors: ["#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"],
    speed: 40,
    brightness: 90,
    block_size: 1,
  },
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

function kelvinToHex(k) {
  if (k <= 2300) return "#FF9329";
  if (k <= 2800) return "#FFAA55";
  if (k <= 3200) return "#FFC080";
  if (k <= 4200) return "#FFE0BA";
  if (k <= 5200) return "#FFF1E0";
  return "#F4F8FF";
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
      title: "Enbrighten Eternity Studio",
    };
    this._hass = null;
    this._openSections = new Set(["speed", "effects"]);
    this._palette = ["#002244", "#69BE28", "#A5ACAF"];
    this._paintColor = "#69BE28";
    this._paintMode = false;
    this._perBulbOverrides = {};
    this._activeZoneFilter = "all";
    this._animTick = 0;
    this._animTimer = null;
    this._calibrationOpen = false;
    this._saveModalOpen = false;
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
      title: "Enbrighten Eternity Studio",
    };
  }

  connectedCallback() {
    if (!this._animTimer) {
      this._animTimer = window.setInterval(() => {
        const snap = this._snapshot();
        if (snap.power && snap.speed > 0) {
          this._animTick = (this._animTick + 1) % 1000;
          this._updatePreviewStrip();
        }
      }, 120);
    }
    this._render();
  }

  disconnectedCallback() {
    if (this._animTimer) {
      window.clearInterval(this._animTimer);
      this._animTimer = null;
    }
  }

  set hass(hass) {
    this._hass = hass;
    const snap = this._snapshot();
    if (Array.isArray(snap.colors) && snap.colors.length > 0 && !this._editingPalette) {
      this._palette = [...snap.colors];
    }
    this._calibrationOpen = Boolean(snap.calibration && snap.calibration.active);
    this._render();
  }

  _snapshot() {
    const hass = this._hass;
    const light = hass?.states?.[this._config.entity];
    const speedState = hass?.states?.[this._config.speed_entity];
    const blockState = hass?.states?.[this._config.block_size_entity];
    const lengthState = hass?.states?.[this._config.strand_length_entity];
    const sceneState = hass?.states?.[this._config.scene_entity];
    const diag = hass?.states?.[this._config.diagnostics_entity];
    const attrs = diag?.attributes || {};

    return {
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
            ? Number(lengthState.state) || 50
            : 50,
      effect: attrs.effect || light?.attributes?.effect || "Solid",
      activeScene: attrs.active_scene || sceneState?.state || null,
      colors: attrs.colors || this._palette,
      connected: diag ? diag.state === "connected" : Boolean(light && light.state !== "unavailable"),
      scenes: attrs.scenes || DEFAULT_SCENES,
      zones: attrs.zones || {},
      calibration: attrs.calibration || { active: false, cursor: 1, landmarks: {} },
    };
  }

  _callService(domain, service, data = {}) {
    if (!this._hass) return;
    this._hass.callService(domain, service, data);
  }

  _toggleSection(key) {
    if (this._openSections.has(key)) {
      this._openSections.delete(key);
    } else {
      this._openSections.add(key);
    }
    this._render();
  }

  _computePuckColor(index, snap) {
    if (this._calibrationOpen) {
      const cursor = snap.calibration?.cursor || 1;
      if (index < cursor) return "rgba(255, 170, 85, 0.35)";
      if (index === cursor) return "#00FF00";
      return "#1a1f2b";
    }
    if (!snap.power) return "#1b202c";

    const override = this._perBulbOverrides[index];
    if (override) {
      return override === "off" ? "#1b202c" : override;
    }

    const colors = this._palette.length ? this._palette : ["#FFFFFF"];
    const blockSize = Math.max(1, snap.blockSize || 1);
    const shift = snap.speed > 0 ? Math.floor(this._animTick / Math.max(1, 11 - Math.floor(snap.speed / 10))) : 0;
    const colorIdx = (Math.floor((index - 1) / blockSize) + shift) % colors.length;
    return colors[colorIdx];
  }

  _updatePreviewStrip() {
    const strip = this.shadowRoot?.querySelector(".roofline-strip");
    if (!strip) return;
    const snap = this._snapshot();
    const pucks = strip.querySelectorAll(".puck");
    pucks.forEach((el, idx) => {
      el.style.background = this._computePuckColor(idx + 1, snap);
    });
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
      const clean = hex.replace("#", "");
      return {
        index: Number(idx),
        r: parseInt(clean.slice(0, 2), 16),
        g: parseInt(clean.slice(2, 4), 16),
        b: parseInt(clean.slice(4, 6), 16),
        brightness: 100,
      };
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
    const snap = this._snapshot();
    const strandLength = Math.max(1, Math.min(200, snap.strandLength || 50));
    const scenes = Object.values(snap.scenes || DEFAULT_SCENES);

    const pucksHtml = Array.from({ length: strandLength }, (_, i) => {
      const idx = i + 1;
      const color = this._computePuckColor(idx, snap);
      return `<button class="puck" data-idx="${idx}" title="Bulb #${idx}" style="background:${color};"></button>`;
    }).join("");

    const zoneLabelsHtml = Object.entries(snap.zones || {})
      .map(([name, indices]) => `<span class="zone-chip">${escapeHtml(name)} (${Number(indices.length) || 0})</span>`)
      .join("");

    const scenesHtml = scenes
      .map((sc) => {
        const isActive = snap.activeScene === sc.name;
        const safeName = escapeHtml(sc.name);
        const safeEffect = escapeHtml(sc.effect || "Custom");
        const swatches = (sc.colors || ["#FFFFFF"])
          .slice(0, 6)
          .map((c) => `<span class="swatch" style="background:${sanitizeColor(c)}"></span>`)
          .join("");
        return `
          <button class="scene-tile ${isActive ? "active" : ""}" data-scene="${safeName}">
            <div class="scene-swatches">${swatches}</div>
            <div class="scene-name">${safeName}</div>
            <div class="scene-meta">${safeEffect} · ${Number(sc.speed ?? 0)}%</div>
          </button>
        `;
      })
      .join("");

    const effectsHtml = HARDWARE_EFFECTS.map(
      (fx) =>
        `<button class="chip ${snap.effect === fx ? "active" : ""}" data-fx="${fx}">${fx}</button>`
    ).join("");

    const kelvinHtml = KELVIN_PRESETS.map(
      (k) =>
        `<button class="kelvin-btn" data-kelvin="${k}">
          <span class="kelvin-dot" style="background:${kelvinToHex(k)}"></span>${k}K
        </button>`
    ).join("");

    const paletteHtml = this._palette
      .map(
        (hex, idx) => {
          const safeHex = sanitizeColor(hex);
          return `
        <div class="palette-stop">
          <input type="color" class="color-input" data-stop="${idx}" value="${safeHex}" />
          <span class="stop-hex">${safeHex}</span>
          ${idx > 0 ? `<button class="mini-btn" data-move="${idx}:-1" title="Move Left">◀</button>` : ""}
          ${idx < this._palette.length - 1 ? `<button class="mini-btn" data-move="${idx}:1" title="Move Right">▶</button>` : ""}
          ${this._palette.length > 1 ? `<button class="mini-btn danger" data-remove="${idx}" title="Remove">✕</button>` : ""}
        </div>`;
        }
      )
      .join("");

    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; font-family: var(--paper-font-body1_-_font-family, system-ui, -apple-system, sans-serif); }
        ha-card { padding: 16px; background: var(--ha-card-background, #141821); color: var(--primary-text-color, #e8edf5); border-radius: 16px; border: 1px solid rgba(255,255,255,0.08); }
        .header { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 12px; flex-wrap: wrap; }
        .title-group { display: flex; align-items: center; gap: 10px; }
        .title { font-size: 1.1rem; font-weight: 700; letter-spacing: 0.01em; }
        .status-pill { font-size: 0.75rem; padding: 3px 10px; border-radius: 999px; background: ${snap.connected ? "rgba(46, 204, 113, 0.16)" : "rgba(231, 76, 60, 0.16)"}; color: ${snap.connected ? "#2ecc71" : "#e74c3c"}; border: 1px solid currentColor; }
        .header-actions { display: flex; align-items: center; gap: 8px; }
        .btn { border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.06); color: inherit; padding: 7px 12px; border-radius: 10px; cursor: pointer; font-size: 0.82rem; font-weight: 600; transition: 0.15s ease; }
        .btn:hover { background: rgba(255,255,255,0.12); }
        .btn.primary { background: #2d7ff9; border-color: #2d7ff9; color: #fff; }
        .btn.power-on { background: #2ecc71; border-color: #2ecc71; color: #09130d; }
        .roofline-box { background: #0c1017; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 12px; margin-bottom: 16px; }
        .roofline-meta { display: flex; justify-content: space-between; align-items: center; font-size: 0.78rem; color: #9aa7bd; margin-bottom: 8px; flex-wrap: wrap; gap: 6px; }
        .roofline-strip { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
        .puck { width: 12px; height: 12px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.2); padding: 0; cursor: pointer; transition: transform 0.1s; }
        .puck:hover { transform: scale(1.35); }
        .zone-chip { font-size: 0.7rem; background: rgba(45,127,249,0.18); color: #8ab8ff; padding: 2px 8px; border-radius: 999px; }
        .section-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
        .section-title { font-size: 0.92rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #a7b4c9; }
        .scenes-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(135px, 1fr)); gap: 10px; margin-bottom: 16px; }
        .scene-tile { display: flex; flex-direction: column; align-items: flex-start; gap: 6px; padding: 10px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.1); background: rgba(255,255,255,0.04); color: inherit; cursor: pointer; text-align: left; }
        .scene-tile.active { border-color: #2d7ff9; background: rgba(45,127,249,0.16); box-shadow: 0 0 0 1px #2d7ff9 inset; }
        .scene-swatches { display: flex; gap: 4px; }
        .swatch { width: 14px; height: 14px; border-radius: 4px; border: 1px solid rgba(255,255,255,0.25); }
        .scene-name { font-weight: 700; font-size: 0.86rem; }
        .scene-meta { font-size: 0.72rem; color: #9aa7bd; }
        .accordion { border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; margin-bottom: 10px; overflow: hidden; background: rgba(255,255,255,0.02); }
        .acc-trigger { width: 100%; display: flex; justify-content: space-between; align-items: center; padding: 12px 14px; background: transparent; border: none; color: inherit; font-weight: 700; font-size: 0.9rem; cursor: pointer; }
        .acc-body { padding: 0 14px 14px; display: ${"block"}; }
        .row { display: flex; align-items: center; gap: 12px; margin: 10px 0; flex-wrap: wrap; }
        .row label { min-width: 140px; font-size: 0.84rem; color: #c1cce0; }
        input[type="range"] { flex: 1; min-width: 150px; accent-color: #2d7ff9; }
        .chip-grid { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
        .chip { padding: 6px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.12); background: rgba(255,255,255,0.04); color: inherit; cursor: pointer; font-size: 0.78rem; }
        .chip.active { background: #2d7ff9; border-color: #2d7ff9; color: #fff; font-weight: 700; }
        .kelvin-btn { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.12); background: rgba(255,255,255,0.04); color: inherit; cursor: pointer; font-size: 0.8rem; }
        .kelvin-dot { width: 12px; height: 12px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.3); }
        .palette-list { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
        .palette-stop { display: inline-flex; align-items: center; gap: 6px; padding: 4px 8px; border-radius: 8px; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); }
        .color-input { width: 28px; height: 24px; border: none; background: transparent; cursor: pointer; }
        .stop-hex { font-family: monospace; font-size: 0.76rem; }
        .mini-btn { border: none; background: rgba(255,255,255,0.1); color: inherit; border-radius: 4px; cursor: pointer; padding: 2px 6px; font-size: 0.72rem; }
        .mini-btn.danger { color: #ff7675; }
        .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.72); display: flex; align-items: center; justify-content: center; z-index: 999; padding: 16px; }
        .modal { background: #181e29; border: 1px solid rgba(255,255,255,0.14); border-radius: 16px; padding: 20px; max-width: 440px; width: 100%; color: #e8edf5; }
        .modal h3 { margin: 0 0 8px; }
        .modal p { font-size: 0.86rem; color: #b5c1d6; line-height: 1.45; }
        .step-row { display: flex; gap: 8px; justify-content: center; margin: 16px 0; }
        .cursor-readout { font-size: 1.6rem; font-weight: 800; text-align: center; color: #2ecc71; margin: 8px 0; }
      </style>

      <ha-card>
        <!-- 1. Header & Interactive Roofline Preview -->
        <div class="header">
          <div class="title-group">
            <span class="title">${escapeHtml(this._config.title)}</span>
            <span class="status-pill">${snap.connected ? "Local LAN" : "Offline"} · ${escapeHtml(snap.effect)}</span>
          </div>
          <div class="header-actions">
            <button class="btn" id="btn-calibrate">Calibrate Strand</button>
            <button class="btn ${snap.power ? "power-on" : ""}" id="btn-power">
              ${snap.power ? "ON" : "OFF"}
            </button>
          </div>
        </div>

        <div class="roofline-box">
          <div class="roofline-meta">
            <span>Roofline Preview · ${strandLength} pucks · Speed ${snap.speed}% · Dim ${snap.brightness}%</span>
            <span>${zoneLabelsHtml || "No zones mapped"}</span>
          </div>
          <div class="roofline-strip">${pucksHtml}</div>
        </div>

        <!-- 2. Scenes Grid (Front & Center, Always Visible) -->
        <div class="section-head">
          <span class="section-title">Scenes</span>
          <button class="btn primary" id="btn-save-scene">+ Save Current</button>
        </div>
        <div class="scenes-grid">${scenesHtml}</div>

        <!-- 3. Collapsible Tuning Cards -->
        <div class="accordion">
          <button class="acc-trigger" data-acc="speed">
            <span>1. Speed & Dimming</span>
            <span>${this._openSections.has("speed") ? "▾" : "▸"}</span>
          </button>
          ${
            this._openSections.has("speed")
              ? `<div class="acc-body">
                  <div class="row">
                    <label>Dimming (${snap.brightness}%)</label>
                    <input id="slider-dim" type="range" min="1" max="100" value="${snap.brightness}" />
                  </div>
                  <div class="row">
                    <label>Speed (${snap.speed}%)</label>
                    <input id="slider-speed" type="range" min="0" max="100" value="${snap.speed}" />
                    <button class="btn" id="btn-freeze">Freeze (0%)</button>
                  </div>
                </div>`
              : ""
          }
        </div>

        <div class="accordion">
          <button class="acc-trigger" data-acc="effects">
            <span>2. Effects & Static Strand Patterns</span>
            <span>${this._openSections.has("effects") ? "▾" : "▸"}</span>
          </button>
          ${
            this._openSections.has("effects")
              ? `<div class="acc-body">
                  <div class="row">
                    <button class="chip ${snap.effect === "Alternating" ? "active" : ""}" id="btn-alternating">Alternating (1 puck)</button>
                    <button class="chip ${snap.effect === "Color Blocks" ? "active" : ""}" id="btn-color-blocks">Color Blocks</button>
                  </div>
                  <div class="row">
                    <label>Pucks per Color Block (${snap.blockSize})</label>
                    <input id="slider-block" type="range" min="1" max="20" value="${snap.blockSize}" />
                  </div>
                  <div class="section-title" style="margin-top:10px;font-size:0.78rem;">21 Native Hardware Effects</div>
                  <div class="chip-grid">${effectsHtml}</div>
                </div>`
              : ""
          }
        </div>

        <div class="accordion">
          <button class="acc-trigger" data-acc="colors">
            <span>3. Color Palette & Kelvin Presets</span>
            <span>${this._openSections.has("colors") ? "▾" : "▸"}</span>
          </button>
          ${
            this._openSections.has("colors")
              ? `<div class="acc-body">
                  <div class="chip-grid">${kelvinHtml}</div>
                  <div class="palette-list">${paletteHtml}</div>
                  <div class="row">
                    ${this._palette.length < 6 ? `<button class="btn" id="btn-add-stop">+ Add Color Stop</button>` : ""}
                    <button class="btn primary" id="btn-apply-palette">Apply Palette</button>
                  </div>
                </div>`
              : ""
          }
        </div>

        <div class="accordion">
          <button class="acc-trigger" data-acc="zones">
            <span>4. Per-Bulb & Roof Zone Programming</span>
            <span>${this._openSections.has("zones") ? "▾" : "▸"}</span>
          </button>
          ${
            this._openSections.has("zones")
              ? `<div class="acc-body">
                  <div class="row">
                    <button class="chip ${this._activeZoneFilter === "all" ? "active" : ""}" data-zone="all">All Eaves</button>
                    <button class="chip ${this._activeZoneFilter === "peaks" ? "active" : ""}" data-zone="peaks">Peaks Only</button>
                    <button class="chip ${this._activeZoneFilter === "corners" ? "active" : ""}" data-zone="corners">Corners Only</button>
                  </div>
                  <div class="row">
                    <label>Paint Color</label>
                    <input type="color" id="input-paint-color" value="${this._paintColor}" />
                    <button class="chip ${this._paintMode ? "active" : ""}" id="btn-paint-mode">
                      ${this._paintMode ? "Paint Mode: ON" : "Toggle Mode"}
                    </button>
                    <button class="btn" id="btn-clear-pucks">Clear Overrides</button>
                  </div>
                </div>`
              : ""
          }
        </div>
      </ha-card>

      ${
        this._calibrationOpen
          ? `<div class="modal-backdrop">
              <div class="modal">
                <h3>End-of-Strand Calibration Wizard</h3>
                <p>Strand length temporarily set to <strong>150</strong>. Bulbs 1..cursor-1 glow dim 2700K white; the cursor bulb is bright green (#00FF00). Step until the green puck sits on your final physical bulb.</p>
                <div class="cursor-readout">Bulb #${snap.calibration?.cursor || 1}</div>
                <div class="step-row">
                  <button class="btn" data-step="-10">-10</button>
                  <button class="btn" data-step="-1">-1</button>
                  <button class="btn" data-step="1">+1</button>
                  <button class="btn" data-step="10">+10</button>
                </div>
                <div class="step-row">
                  <button class="btn" data-landmark="peaks">Tag Peak</button>
                  <button class="btn" data-landmark="corners">Tag Corner</button>
                </div>
                <div class="step-row" style="justify-content:flex-end;">
                  <button class="btn" id="btn-cal-cancel">Cancel</button>
                  <button class="btn primary" id="btn-cal-commit">Lock Strand Length</button>
                </div>
              </div>
            </div>`
          : ""
      }

      ${
        this._saveModalOpen
          ? `<div class="modal-backdrop">
              <div class="modal">
                <h3>Save Current Scene</h3>
                <p>Save the active mode, palette, speed, brightness, and per-bulb overrides as a reusable tile.</p>
                <div class="row">
                  <input id="input-scene-name" type="text" placeholder="e.g. Winter Warm" style="flex:1;padding:8px;border-radius:8px;border:1px solid rgba(255,255,255,0.2);background:#0c1017;color:#fff;" />
                </div>
                <div class="step-row" style="justify-content:flex-end;">
                  <button class="btn" id="btn-save-cancel">Cancel</button>
                  <button class="btn primary" id="btn-save-confirm">Save Scene</button>
                </div>
              </div>
            </div>`
          : ""
      }
    `;

    this._bindEvents(snap);
  }

  _bindEvents(snap) {
    const root = this.shadowRoot;
    root.getElementById("btn-power")?.addEventListener("click", () => {
      this._callService("light", snap.power ? "turn_off" : "turn_on", {
        entity_id: this._config.entity,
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

    root.querySelectorAll(".puck").forEach((el) => {
      el.addEventListener("click", () => this._handlePuckClick(Number(el.dataset.idx)));
    });

    root.querySelectorAll(".scene-tile").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("select", "select_option", {
          entity_id: this._config.scene_entity,
          option: el.dataset.scene,
        });
      });
    });

    root.querySelectorAll(".acc-trigger").forEach((el) => {
      el.addEventListener("click", () => this._toggleSection(el.dataset.acc));
    });

    root.getElementById("slider-dim")?.addEventListener("change", (e) => {
      const pct = Number(e.target.value);
      this._callService("light", "turn_on", {
        entity_id: this._config.entity,
        brightness: Math.round((pct / 100) * 255),
      });
    });

    root.getElementById("slider-speed")?.addEventListener("change", (e) => {
      this._callService("number", "set_value", {
        entity_id: this._config.speed_entity,
        value: Number(e.target.value),
      });
    });

    root.getElementById("btn-freeze")?.addEventListener("click", () => {
      this._callService("number", "set_value", {
        entity_id: this._config.speed_entity,
        value: 0,
      });
    });

    root.getElementById("btn-alternating")?.addEventListener("click", () => {
      this._callService("enbrighten_local", "set_static_block_pattern", {
        entity_id: this._config.entity,
        colors: this._palette,
        block_size: 1,
        brightness: snap.brightness,
      });
    });

    root.getElementById("btn-color-blocks")?.addEventListener("click", () => {
      this._callService("enbrighten_local", "set_static_block_pattern", {
        entity_id: this._config.entity,
        colors: this._palette,
        block_size: Math.max(2, snap.blockSize || 2),
        brightness: snap.brightness,
      });
    });

    root.getElementById("slider-block")?.addEventListener("change", (e) => {
      this._callService("number", "set_value", {
        entity_id: this._config.block_size_entity,
        value: Number(e.target.value),
      });
    });

    root.querySelectorAll("[data-fx]").forEach((el) => {
      el.addEventListener("click", () => {
        this._callService("enbrighten_local", "set_hardware_scene", {
          entity_id: this._config.entity,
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
          entity_id: this._config.entity,
          color_temp_kelvin: Number(el.dataset.kelvin),
        });
      });
    });

    root.querySelectorAll(".color-input").forEach((el) => {
      el.addEventListener("change", (e) => {
        this._editingPalette = true;
        this._palette[Number(el.dataset.stop)] = e.target.value.toUpperCase();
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
      this._paintColor = e.target.value.toUpperCase();
    });

    root.getElementById("btn-paint-mode")?.addEventListener("click", () => {
      this._paintMode = !this._paintMode;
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

    root.getElementById("btn-save-cancel")?.addEventListener("click", () => {
      this._saveModalOpen = false;
      this._render();
    });

    root.getElementById("btn-save-confirm")?.addEventListener("click", () => {
      const input = root.getElementById("input-scene-name");
      const name = input?.value?.trim();
      if (name) {
        this._callService("enbrighten_local", "save_scene", { name });
      }
      this._saveModalOpen = false;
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
