# Enbrighten Eternity Local (Zero-Cloud Home Assistant Integration)

100% local, zero-cloud Home Assistant custom integration (`custom_components/enbrighten_local`) paired with a custom Lovelace studio card (`enbrighten-studio-card.js`) for **Enbrighten Eternity Eave Lights** over Tuya LAN Protocol v3.5 and local BLE Wi-Fi provisioning.

---

## 1. Triggering BLE Pairing Mode on the Enbrighten Controller

1. **Button Method (Recommended):**
   - Power on the Enbrighten Eternity controller.
   - Press and hold the physical **Pair / Power** button on the inline controller box for **5–7 seconds** until the status LED (and attached strand) begins **blinking rapidly** (approx. 2 flashes/sec).
2. **Power-Cycle Method (If Button Is Inaccessible):**
   - Power off the controller for 10 seconds, then power on and toggle power **OFF → ON** 3 times in 2-second intervals (`ON → OFF → ON → OFF → ON`).
   - On the third cycle, the controller enters Tuya BLE + EZ pairing mode and begins advertising service UUID `0000fd50-0000-1000-8000-00805f9b34fb` (Manufacturer ID `0x07D0`).

> **Note:** Ensure your Home Assistant host has a Bluetooth adapter or an **ESPHome Bluetooth Proxy** within range of the controller during initial BLE provisioning.

---

## 2. Installation (Manual & HACS)

### Manual Installation
1. Copy the entire `custom_components/enbrighten_local/` directory into your Home Assistant `/config/custom_components/` folder.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration → Enbrighten Eternity Local**.

### HACS Custom Repository
1. Open **HACS → Integrations → ⋮ → Custom repositories**.
2. Add the repository URL and select **Integration**.
3. Install **Enbrighten Eternity Local** and restart Home Assistant.

### Lovelace Studio Card
The integration automatically serves `enbrighten-studio-card.js` at `/enbrighten_local/enbrighten-studio-card.js` and registers it as a Lovelace module resource.
To add the card to a dashboard:
```yaml
type: custom:enbrighten-studio-card
entity: light.eternity_eave_lights
title: Enbrighten Eternity Studio
```

---

## 3. Adding Your Controller (3 Setup Paths)

1. **Provision New Controller via Bluetooth (Zero Cloud):**
   - Put the controller in pairing mode (rapidly blinking).
   - Select the discovered controller in the UI, enter your **2.4 GHz IoT Wi-Fi SSID & password**, and click **Submit**.
   - The integration generates a random 16-byte `local_key` and 22-character `virtual_id` offline, injects them over BLE, listens on UDP `6666`/`6667` for the controller to join Wi-Fi, and verifies TCP port `6668` (Tuya v3.5).
2. **Direct Local Entry:**
   - Enter an existing `device_id` (e.g., `eb394cbc275ebdaaf1va1l`), 16-character `local_key`, and LAN `ip_address`.
3. **Optional Legacy Cloud Key Fetch:**
   - Pull your `local_key` once from Tuya OpenAPI before blocking WAN access on your firewall.

---

## 4. IoT VLAN Firewall Rules (Zero-Cloud Isolation)

Configure your router/firewall (UniFi, OPNsense, pfSense) so the Enbrighten controller operates exclusively on your 2.4 GHz IoT VLAN with **zero internet access**:

| Rule | Direction | Source | Destination | Port / Protocol | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | LAN → IoT | Home Assistant IP | Enbrighten Controller IP | TCP `6668` | **Allow** |
| 2 | IoT → LAN | Enbrighten Controller IP | Home Assistant IP | UDP `6666`, `6667` | **Allow** (Discovery) |
| 3 | LAN ↔ IoT | Home Assistant IP | Enbrighten Controller IP | Established / Related | **Allow** |
| 4 | IoT → WAN | Enbrighten Controller IP / IoT VLAN | Any (`0.0.0.0/0`) | Any | **Block / Drop** |

Assign a **DHCP Static Lease** to your controller's MAC address (e.g., `f8:17:2d:ac:84:12`) so its IP never changes.

---

## 5. End-of-Strand Calibration Wizard

1. Click **Calibrate Strand** in the Enbrighten Studio Card header.
2. The wizard temporarily sets the strand length to **150**, illuminates bulbs `1..(cursor - 1)` in dim warm white (`2700K` at `15%`), and lights the cursor puck in **bright green (`#00FF00` at `100%`)**.
3. Use **`-10`**, **`-1`**, **`+1`**, **`+10`** to step the green marker to the final physical puck on your roofline.
4. Optionally click **Tag Peak** or **Tag Corner** while stepping past roof landmarks to populate roof zones automatically.
5. Click **Lock Strand Length** to commit the exact bulb count to the controller's flash memory.
