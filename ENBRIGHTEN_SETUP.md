# Enbrighten Eternity Local (Zero-Cloud Home Assistant Integration)

100% local, zero-cloud Home Assistant custom integration (`custom_components/enbrighten_local`) paired with a theme-adaptive Lovelace studio card (`enbrighten-studio-card.js`) for **Enbrighten Eternity Eave Lights** over Tuya LAN Protocol v3.5 and local BLE Wi-Fi provisioning.

---

## Installation (HACS & Manual)

### HACS Custom Repository
1. Open **HACS → Integrations → ⋮ → Custom repositories**.
2. Add this repository URL and select **Integration**.
3. Install **Enbrighten Eternity Local** and restart Home Assistant.

### Manual Installation
1. Copy `custom_components/enbrighten_local/` into your Home Assistant `/config/custom_components/` directory.
2. Restart Home Assistant.

### Lovelace Studio Card
The integration automatically serves `enbrighten-studio-card.js` at `/enbrighten_local/enbrighten-studio-card.js` and registers it as a Lovelace module resource. Add the card to any dashboard:

```yaml
type: custom:enbrighten-studio-card
entity: light.eternity_eave_lights
title: Eternity Eave Lights
```

---

## Migrating & Setting Up Your Controller

You have two paths to move your Enbrighten Eternity lights onto local Home Assistant control:

- **Option 1: Direct Local Takeover (Recommended)** — Fast, keeps your current Wi-Fi pairing and saved strand length intact, and requires no physical reset.
- **Option 2: Zero-Cloud BLE Re-Provisioning** — Completely dissociates the controller from cloud servers with a freshly generated offline `local_key`.

---

### Option 1: Direct Local Takeover (Recommended, No Physical Reset Required)

Because an already-installed controller is connected to Wi-Fi and has your strand length saved, you can take over local control without climbing up to the control box:

1. **Find the Controller's Local LAN IP:**
   - Check your router's DHCP client list for the Enbrighten controller's MAC address (`<CONTROLLER_MAC>`) and assign it a **static DHCP IP reservation** on your 2.4 GHz IoT network/VLAN.
   - *Verify:* Confirm the controller responds to a local `ping` from your network.
2. **Extract the Existing Local Key Once (Enbrighten OEM Login):**
   - Go to **Settings → Devices & Services → Add Integration → Enbrighten Eternity Local**.
   - Choose **Optional Legacy Cloud Key Fetch (One-Time)** and sign in with your **Enbrighten App Email**, **Enbrighten App Password**, and **Country Code** (`1` for US/Canada).
   - *(Why this works where `iot.tuya.com` fails: Enbrighten devices use Enbrighten's white-labeled Tuya OEM schema, so the integration bootstraps `oem.json` from `ghcr.io/ctrought/enbrighten2mqtt` automatically and authenticates directly against Enbrighten's mobile OEM API.)*
   - Select your discovered controller, enter or auto-discover its static LAN IP, and submit.
   - *Verify:* Confirm the device is added and toggling `light.eternity_eave_lights` controls the lights immediately.
4. **Sever Cloud Access:**
   - Force-close the official Enbrighten mobile app (so it does not contend for the controller's single TCP port `6668` socket) and create a firewall rule blocking WAN/internet access for the controller's IP/MAC.
   - *Verify:* Disable Wi-Fi on your phone (test over cellular) and confirm the official Enbrighten app shows the lights offline while Home Assistant continues controlling them locally.

---

### Option 2: Zero-Cloud BLE Re-Provisioning (Total Cloud Severance)

If you want the controller completely dissociated from cloud servers with a brand-new locally generated key, reset and re-pair it over Bluetooth:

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

## End-of-Strand Calibration Wizard

1. Click **Calibrate strand** in the top-right corner of the Studio Card.
2. The wizard temporarily sets strand length to **150**, lights bulbs `1..(cursor - 1)` in dim warm white (`2700K` at `15%`), and lights bulb `cursor` in **bright green (`#00FF00` at `100%`)**.
3. Use **`-10`**, **`-1`**, **`+1`**, **`+10`** to step the green marker onto your final physical puck, optionally tagging **Peak** or **Corner** landmarks along the way.
4. Click **Lock strand length** to write the exact bulb count into the controller's flash memory.
