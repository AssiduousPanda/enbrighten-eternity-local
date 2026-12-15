# Enbrighten Eternity Local (Zero-Cloud Home Assistant Integration)

100% local, zero-cloud Home Assistant custom integration (`custom_components/enbrighten_local`) paired with a theme-adaptive Lovelace studio card (`enbrighten-studio-card.js`) for **Enbrighten Eternity Eave Lights** over Tuya LAN Protocol (`v3.5` / `v3.4` / `v3.3`) and local BLE Wi-Fi provisioning.

---

## Features

- **100% Local LAN Control:** Direct TCP port `6668` control with automatic protocol version probing (`3.5` → `3.4` → `3.3`), non-blocking command dispatch, and persistent socket recovery.
- **Two Onboarding Paths:**
  - **Enbrighten Account Key Extraction (One-Time):** Sign in once with your Enbrighten app email & password to extract your `local_key` (no Tuya Developer Portal project needed), then block WAN access.
  - **Zero-Cloud BLE Provisioning:** Pair factory-reset controllers directly over Bluetooth (`0xFD50` / `0x07D0`) using offline-generated credentials.
- **Theme-Adaptive Lovelace Studio Card:**
  - Automatically served and cache-busted by Home Assistant (`add_extra_js_url`), adapting to your native HA Light or Dark theme.
  - **Scenes-First Grid:** 43 built-in presets across **Architectural**, **Holidays**, **Seasons**, and **Celebration**, plus **Save current** and per-tile **`✎` Edit / Rename / Categorize / Overwrite / Delete**.
  - **Single-Change Tuning:** Adjust RGB palette (`1–6` stops), `2200K–6000K` dedicated-white Kelvin presets, `1–4` puck static blocks, any of the 21 native hardware effects, dimming, or speed independently without overwriting other settings.
  - **End-of-Strand Calibration Wizard:** Step a green marker puck (`-10`, `-1`, `+1`, `+10`) to your final physical bulb, tag roof peaks/corners, and lock the strand length into controller flash.

---

## Installation (HACS & Manual)

### HACS (Recommended)
1. Open **HACS → Integrations → ⋮ → Custom repositories**.
2. Add `https://github.com/AssiduousPanda/enbrighten-eternity-local` and select **Integration**.
3. Install **Enbrighten Eternity Local** and restart Home Assistant.
4. Future releases appear automatically under **Settings → System → Updates**.

### Manual Installation
1. Copy `custom_components/enbrighten_local/` into your Home Assistant `/config/custom_components/` directory.
2. Restart Home Assistant.

### Adding the Studio Card to a Dashboard
The integration automatically registers `/enbrighten_local/enbrighten-studio-card.js?v=<version>` in Home Assistant's frontend — no manual Lovelace resource entry is required. Add the card to any dashboard:

```yaml
type: custom:enbrighten-studio-card
entity: light.eternity_eave_lights
title: Eternity Eave Lights
```

---

## Setting Up Your Controller

You have two paths to move your Enbrighten Eternity lights onto local Home Assistant control:

- **Option 1: One-Time Enbrighten Key Extraction (Recommended)** — Keeps your current Wi-Fi pairing and saved strand length intact without touching the physical controller.
- **Option 2: Zero-Cloud BLE Re-Provisioning** — Factory-resets the controller and provisions it locally over Bluetooth with a freshly generated offline `local_key`.

---

### Option 1: One-Time Enbrighten Key Extraction (Recommended)

Because an already-installed controller is connected to Wi-Fi and has your strand length saved, you can take over local control from Home Assistant:

1. **Assign a Static DHCP IP:**
   - In your router's DHCP settings, find your Enbrighten controller on your 2.4 GHz IoT network/VLAN and assign it a **static IP reservation**.
   - *Verify:* Confirm the controller responds to a local `ping` at that IP.
2. **Extract Your Local Key in Home Assistant:**
   - Go to **Settings → Devices & Services → Add Integration → Enbrighten Eternity Local**.
   - Choose **Optional Legacy Cloud Key Fetch (One-Time)**.
   - Enter your **Enbrighten App Email**, **Enbrighten App Password**, and **Country Code** (`1` for US/Canada).
   - *(Note: The integration automatically bootstraps `oem.json` from `ghcr.io/ctrought/enbrighten2mqtt` and authenticates against Enbrighten's mobile OEM API — no `iot.tuya.com` developer account is needed.)*
   - Select your discovered controller, enter its static LAN IP (or leave blank to auto-discover via UDP `6666`/`6667`), and submit.
   - *Verify:* Toggle `light.eternity_eave_lights` in Home Assistant and confirm the eave lights respond immediately.
3. **Sever Cloud Access:**
   - Force-close the official Enbrighten mobile app (so it does not contend for the controller's single TCP port `6668` socket) and add a firewall rule blocking WAN/internet access for the controller's IP/MAC.
   - *Verify:* Disable Wi-Fi on your phone (test over cellular) and confirm the Enbrighten app shows the lights offline while Home Assistant continues controlling them locally.

> **Already have your `device_id` and 16-char `local_key`?** Choose **Direct Local Entry** in the setup menu instead.

---

### Option 2: Zero-Cloud BLE Re-Provisioning (Total Cloud Severance)

If you want the controller completely dissociated from cloud servers with a brand-new offline-generated key:

1. **Enter BLE Pairing Mode:**
   - **From the app (ground level):** Open the device settings screen in the Enbrighten app and tap **Remove Device**. This factory-resets the controller and places it into rapid-blinking BLE pairing mode.
   - **Physical fallback:** Hold the inline controller's **Pair / Power** button for 5–7 seconds (or power-cycle `ON → OFF → ON → OFF → ON` in 2-second intervals) until the lights blink rapidly.
   - *Verify:* Watch the eave lights begin flashing rapidly.
2. **Ensure Bluetooth Proximity:**
   - Confirm your Home Assistant host or an **ESPHome Bluetooth Proxy** is within Bluetooth range of the exterior controller box.
   - *Verify:* Check **Settings → Devices & Services → Bluetooth** in Home Assistant to confirm active scanning.
3. **Provision Locally in Home Assistant:**
   - Go to **Settings → Devices & Services → Add Integration → Enbrighten Eternity Local**.
   - Select **Provision New Controller via Bluetooth (Zero Cloud)**, pick the discovered controller (`0xFD50` / `0x07D0`), and enter your 2.4 GHz IoT Wi-Fi SSID and password.
   - *Verify:* Watch the eave lights stop flashing and appear as active entities in Home Assistant.
4. **Re-Run End-of-Strand Calibration:**
   - Because a factory reset clears the controller's flash memory, open the Studio Card, click **Calibrate strand**, step the green cursor puck to your final physical bulb, and click **Lock strand length**.
   - *Verify:* Trigger a `Chase` effect and confirm the animation terminates cleanly at the last physical puck.

---

## IoT VLAN Firewall Rules (Zero-Cloud Isolation)

Configure your router/firewall so the controller operates exclusively on your 2.4 GHz IoT VLAN with **zero internet access**:

| Rule | Direction | Source | Destination | Port / Protocol | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | LAN → IoT | Home Assistant IP | Controller Static IP | TCP `6668` | **Allow** |
| 2 | IoT → LAN | Controller Static IP | Home Assistant IP | UDP `6666`, `6667` | **Allow** (Discovery) |
| 3 | LAN ↔ IoT | Home Assistant IP | Controller Static IP | Established / Related | **Allow** |
| 4 | IoT → WAN | Controller Static IP / IoT VLAN | Any (`0.0.0.0/0`) | Any | **Block / Drop** |

---

## Troubleshooting & Diagnostics

- **Connection & Protocol State:** Inspect `sensor.eternity_eave_lights_diagnostics` in **Developer Tools → States** to view `connected`, `protocol_version`, `raw_dp106`, `discovered_dps`, and `last_error`.
- **Download Diagnostics:** Go to **Settings → Devices & Services → Enbrighten Eternity Local → ⋮ → Download diagnostics** (your `local_key` is automatically redacted).
- **Tuya `Err 914`:** Indicates a `local_key` mismatch. Delete the integration entry and re-add using **Optional Legacy Cloud Key Fetch (One-Time)** or **BLE Re-Provisioning**.
- **Lights Unavailable / Socket Busy:** Ensure the official Enbrighten mobile app is force-closed on devices on the same Wi-Fi, as the controller only accepts one active TCP `6668` client at a time.
