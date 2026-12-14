"""Config flow for Enbrighten Eternity Local (BLE Zero-Cloud, Direct Local, Legacy Cloud Fetch)."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from typing import Any
from urllib import request as urllib_request

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_DEVICE_ID,
    CONF_IP_ADDRESS,
    CONF_LOCAL_KEY,
    CONF_MAC_ADDRESS,
    CONF_STRAND_LENGTH,
    CONF_TIMEZONE,
    DEFAULT_TIMEZONE,
    DOMAIN,
)
from .provisioner import TuyaBleProvisioner, is_tuya_unprovisioned_adv

_LOGGER = logging.getLogger(__name__)

TUYA_CLOUD_ENDPOINTS = {
    "us": "https://openapi.tuyaus.com",
    "eu": "https://openapi.tuyaeu.com",
    "cn": "https://openapi.tuyacn.com",
    "in": "https://openapi.tuyain.com",
}


def _fetch_tuya_local_key_sync(
    region: str,
    access_id: str,
    access_secret: str,
    device_id: str,
) -> str:
    """One-time legacy Tuya OpenAPI request to retrieve a device's local_key."""
    base_url = TUYA_CLOUD_ENDPOINTS.get(region, TUYA_CLOUD_ENDPOINTS["us"])

    def _signed_get(path: str, access_token: str = "") -> dict[str, Any]:
        ts = str(int(time.time() * 1000))
        content_hash = hashlib.sha256(b"").hexdigest()
        string_to_sign = f"GET\n{content_hash}\n\n{path}"
        sign_str = access_id + access_token + ts + string_to_sign
        sign = hmac.new(
            access_secret.encode("utf-8"),
            sign_str.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest().upper()
        headers = {
            "client_id": access_id,
            "sign": sign,
            "t": ts,
            "sign_method": "HMAC-SHA256",
        }
        if access_token:
            headers["access_token"] = access_token
        req = urllib_request.Request(f"{base_url}{path}", headers=headers, method="GET")
        with urllib_request.urlopen(req, timeout=10) as resp:  # noqa: S310
            return json.loads(resp.read().decode("utf-8"))

    token_resp = _signed_get("/v1.0/token?grant_type=1")
    if not token_resp.get("success"):
        raise ValueError(token_resp.get("msg", "Tuya token request failed"))
    token = token_resp["result"]["access_token"]

    dev_resp = _signed_get(f"/v1.0/devices/{device_id}", access_token=token)
    if not dev_resp.get("success"):
        raise ValueError(dev_resp.get("msg", "Tuya device query failed"))
    local_key = dev_resp["result"].get("local_key", "")
    if not local_key:
        raise ValueError("Cloud response did not include local_key")
    return local_key


class EnbrightenLocalConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the multi-path config flow for Enbrighten Eternity Local."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize flow state."""
        self._discovered_ble: dict[str, Any] = {}
        self._selected_address: str | None = None

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> FlowResult:
        """Present the 3 setup paths."""
        return self.async_show_menu(
            step_id="user",
            menu_options=["ble_scan", "direct_local", "legacy_cloud"],
        )

    async def async_step_bluetooth(
        self,
        discovery_info: bluetooth.BluetoothServiceInfoBleak,
    ) -> FlowResult:
        """Handle automatic HA Bluetooth discovery of an unprovisioned controller."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._discovered_ble[discovery_info.address] = discovery_info
        self._selected_address = discovery_info.address
        self.context["title_placeholders"] = {
            "name": discovery_info.name or discovery_info.address
        }
        return await self.async_step_ble_wifi()

    async def async_step_ble_scan(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> FlowResult:
        """Path 1a: Scan HA Bluetooth for unprovisioned Enbrighten controllers."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._selected_address = user_input["controller"]
            return await self.async_step_ble_wifi()

        self._discovered_ble.clear()
        for info in bluetooth.async_discovered_service_info(self.hass, connectable=True):
            if is_tuya_unprovisioned_adv(info.service_uuids, info.manufacturer_data):
                self._discovered_ble[info.address] = info

        if not self._discovered_ble:
            provisioner = TuyaBleProvisioner()
            try:
                found = await provisioner.async_scan_controllers(timeout=5.0)
                for dev in found:
                    self._discovered_ble[dev.address] = dev
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("BLE fallback scan error: %s", err)

        if not self._discovered_ble:
            errors["base"] = "no_ble_devices"
            return self.async_show_form(
                step_id="ble_scan",
                data_schema=vol.Schema({}),
                errors=errors,
            )

        choices = {
            addr: f"{getattr(info, 'name', None) or 'Enbrighten Controller'} ({addr})"
            for addr, info in self._discovered_ble.items()
        }
        return self.async_show_form(
            step_id="ble_scan",
            data_schema=vol.Schema({vol.Required("controller"): vol.In(choices)}),
            errors=errors,
        )

    async def async_step_ble_wifi(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> FlowResult:
        """Path 1b: Prompt for 2.4 GHz Wi-Fi credentials and provision over BLE."""
        errors: dict[str, str] = {}

        if user_input is not None:
            address = self._selected_address or ""
            ble_info = self._discovered_ble.get(address)
            ble_device = getattr(ble_info, "device", address) if ble_info else address
            provisioner = TuyaBleProvisioner()
            try:
                result = await provisioner.async_provision(
                    ble_device=ble_device,
                    ssid=user_input["ssid"],
                    password=user_input["password"],
                    timezone=user_input.get(CONF_TIMEZONE, DEFAULT_TIMEZONE),
                )
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("BLE provisioning failed for %s: %s", address, err)
                errors["base"] = "ble_provision_failed"
            else:
                await self.async_set_unique_id(result.device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Enbrighten Eternity ({result.ip_address or result.device_id})",
                    data={
                        CONF_DEVICE_ID: result.device_id,
                        CONF_LOCAL_KEY: result.local_key,
                        CONF_IP_ADDRESS: result.ip_address,
                        CONF_MAC_ADDRESS: result.mac_address,
                        CONF_TIMEZONE: result.timezone,
                        CONF_STRAND_LENGTH: int(user_input.get(CONF_STRAND_LENGTH, 50)),
                    },
                )

        return self.async_show_form(
            step_id="ble_wifi",
            data_schema=vol.Schema(
                {
                    vol.Required("ssid"): str,
                    vol.Required("password"): str,
                    vol.Optional(CONF_TIMEZONE, default=DEFAULT_TIMEZONE): str,
                    vol.Optional(CONF_STRAND_LENGTH, default=50): vol.All(
                        vol.Coerce(int), vol.Range(min=1, max=200)
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_direct_local(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> FlowResult:
        """Path 2: Direct local entry of device_id, local_key, and ip_address."""
        errors: dict[str, str] = {}

        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID].strip()
            local_key = user_input[CONF_LOCAL_KEY].strip()
            ip_address = user_input[CONF_IP_ADDRESS].strip()

            try:
                await TuyaBleProvisioner.async_verify_tcp_6668(
                    ip_address=ip_address,
                    device_id=device_id,
                    local_key=local_key,
                )
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Direct local TCP 6668 check failed for %s: %s", ip_address, err)
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Enbrighten Eternity ({ip_address})",
                    data={
                        CONF_DEVICE_ID: device_id,
                        CONF_LOCAL_KEY: local_key,
                        CONF_IP_ADDRESS: ip_address,
                        CONF_MAC_ADDRESS: user_input.get(CONF_MAC_ADDRESS, "").strip(),
                        CONF_STRAND_LENGTH: int(user_input.get(CONF_STRAND_LENGTH, 50)),
                    },
                )

        return self.async_show_form(
            step_id="direct_local",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): str,
                    vol.Required(CONF_LOCAL_KEY): str,
                    vol.Required(CONF_IP_ADDRESS): str,
                    vol.Optional(CONF_MAC_ADDRESS, default=""): str,
                    vol.Optional(CONF_STRAND_LENGTH, default=50): vol.All(
                        vol.Coerce(int), vol.Range(min=1, max=200)
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_legacy_cloud(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> FlowResult:
        """Path 3: Optional one-time legacy cloud key fetch before blocking WAN."""
        errors: dict[str, str] = {}

        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID].strip()
            ip_address = user_input[CONF_IP_ADDRESS].strip()
            try:
                local_key = await self.hass.async_add_executor_job(
                    _fetch_tuya_local_key_sync,
                    user_input["region"],
                    user_input["access_id"].strip(),
                    user_input["access_secret"].strip(),
                    device_id,
                )
                await TuyaBleProvisioner.async_verify_tcp_6668(
                    ip_address=ip_address,
                    device_id=device_id,
                    local_key=local_key,
                )
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Legacy cloud key fetch failed: %s", err)
                errors["base"] = "cloud_fetch_failed"
            else:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Enbrighten Eternity ({ip_address})",
                    data={
                        CONF_DEVICE_ID: device_id,
                        CONF_LOCAL_KEY: local_key,
                        CONF_IP_ADDRESS: ip_address,
                        CONF_STRAND_LENGTH: int(user_input.get(CONF_STRAND_LENGTH, 50)),
                    },
                )

        return self.async_show_form(
            step_id="legacy_cloud",
            data_schema=vol.Schema(
                {
                    vol.Required("region", default="us"): vol.In(list(TUYA_CLOUD_ENDPOINTS.keys())),
                    vol.Required("access_id"): str,
                    vol.Required("access_secret"): str,
                    vol.Required(CONF_DEVICE_ID): str,
                    vol.Required(CONF_IP_ADDRESS): str,
                    vol.Optional(CONF_STRAND_LENGTH, default=50): vol.All(
                        vol.Coerce(int), vol.Range(min=1, max=200)
                    ),
                }
            ),
            errors=errors,
        )
