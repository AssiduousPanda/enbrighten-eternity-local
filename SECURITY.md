# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `1.0.x` (main) | Yes |

## Security Architecture

`enbrighten_local` is designed for **zero-cloud, local-only operation**:

- **Offline Credential Generation:** BLE Wi-Fi provisioning generates a cryptographically random 16-byte `local_key`, 22-character `virtual_id`, and `pairing_token` using Python's `secrets` module without contacting any cloud endpoint.
- **Encrypted Local Control:** Runtime LAN communication uses Tuya Protocol v3.5 (AES-GCM over TCP port `6668`).
- **Diagnostic Redaction:** `sensor.eternity_eave_lights_diagnostics` exposes `dp106` state, bulb count, and zone maps, and never exposes `local_key`, Wi-Fi passwords, or cloud credentials.
- **No External CDN Dependencies:** `enbrighten-studio-card.js` is bundled as a self-contained ES module served locally by Home Assistant so dashboards work on isolated IoT VLANs without internet access.

## Deployment Hardening Recommendations

1. **Isolate the Controller on an IoT VLAN:** Block all WAN egress (`0.0.0.0/0`) from the controller's IP and allow only Home Assistant ↔ Controller traffic on TCP `6668` and UDP `6666`/`6667`.
2. **Use Static DHCP Leases:** Pin the controller's MAC address to a static IPv4 address so firewall rules and `ConfigEntry` targets remain stable.
3. **Never Commit Credentials:** Do not commit `local_key`, Wi-Fi SSIDs/passwords, or Home Assistant `.storage/` files to version control.
4. **Optional Legacy Cloud Fetch:** If you use the one-time Tuya OpenAPI key-fetch path, revoke or rotate the temporary Tuya Cloud project secret afterward and block WAN access.

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities. Instead:

1. Use GitHub's **Private Vulnerability Reporting** ("Security → Advisories → Report a vulnerability") once the repository is public, or contact the maintainer directly.
2. Include a clear description, reproduction steps, affected component (`provisioner.py`, `protocol_dp106.py`, `coordinator.py`, `enbrighten-studio-card.js`), and any suggested remediation.
3. You can expect an initial acknowledgment within 72 hours.
