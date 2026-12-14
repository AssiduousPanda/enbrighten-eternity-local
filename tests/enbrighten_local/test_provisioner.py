"""Unit tests for Zero-Cloud Tuya BLE Wi-Fi Provisioning Engine."""

from __future__ import annotations

import json
import unittest

from tests.enbrighten_local._loader import load_submodule

const = load_submodule("const")
provisioner = load_submodule("provisioner")


class _FakeCharacteristic:
    def __init__(self, uuid: str, props: list[str]) -> None:
        self.uuid = uuid
        self.properties = props


class _FakeService:
    def __init__(self) -> None:
        self.uuid = const.TUYA_BLE_SERVICE_UUID
        self.characteristics = [
            _FakeCharacteristic(const.TUYA_BLE_WRITE_CHAR_UUID, ["write-without-response"]),
            _FakeCharacteristic(const.TUYA_BLE_NOTIFY_CHAR_UUID, ["notify"]),
        ]


class _FakeBleakClient:
    written_chunks: list[bytes] = []

    def __init__(self, device) -> None:
        self.device = device
        self.services = [_FakeService()]

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def start_notify(self, _char, _cb) -> None:
        return None

    async def stop_notify(self, _char) -> None:
        return None

    async def write_gatt_char(self, _char, data: bytes, response: bool = False) -> None:
        _FakeBleakClient.written_chunks.append(data)


class TestBleProvisioner(unittest.IsolatedAsyncioTestCase):
    """Verify BLE advertisement matching, framing, credentials, and provisioning."""

    def test_advertisement_matching(self) -> None:
        self.assertTrue(
            provisioner.is_tuya_unprovisioned_adv([const.TUYA_BLE_SERVICE_UUID], {})
        )
        self.assertTrue(
            provisioner.is_tuya_unprovisioned_adv([], {0x07D0: b"\x00\x04"})
        )
        self.assertFalse(
            provisioner.is_tuya_unprovisioned_adv(["0000180f-0000-1000-8000-00805f9b34fb"], {0x004C: b"\x01"})
        )

    def test_generate_local_credentials(self) -> None:
        creds1 = provisioner.generate_local_credentials()
        creds2 = provisioner.generate_local_credentials()
        self.assertEqual(len(creds1.local_key), 16)
        self.assertEqual(len(creds1.virtual_id), 22)
        self.assertEqual(len(creds1.pairing_token), 8)
        self.assertNotEqual(creds1.local_key, creds2.local_key)
        self.assertNotEqual(creds1.virtual_id, creds2.virtual_id)

    def test_ble_packet_framing_and_crc_roundtrip(self) -> None:
        payload = b'{"ssid":"IoT_24G","pwd":"secret"}'
        pkt = provisioner.build_ble_packet(seq=1, cmd=provisioner.CMD_WIFI_CONFIG, payload=payload)
        sec_flag, seq, cmd, parsed_payload, ack = provisioner.parse_ble_packet(pkt)
        self.assertEqual(sec_flag, provisioner.SEC_FLAG_NONE)
        self.assertEqual(seq, 1)
        self.assertEqual(cmd, provisioner.CMD_WIFI_CONFIG)
        self.assertEqual(parsed_payload, payload)
        self.assertEqual(ack, 0)

    def test_encrypted_ble_packet_roundtrip(self) -> None:
        key = b"0123456789abcdef"
        payload = b"hello_tuya_ble"
        pkt = provisioner.build_ble_packet(
            seq=3,
            cmd=provisioner.CMD_PAIR,
            payload=payload,
            security_flag=provisioner.SEC_FLAG_SESSION_KEY,
            session_key=key,
        )
        sec_flag, seq, cmd, parsed_payload, _ = provisioner.parse_ble_packet(pkt, session_key=key)
        self.assertEqual(sec_flag, provisioner.SEC_FLAG_SESSION_KEY)
        self.assertEqual(seq, 3)
        self.assertEqual(cmd, provisioner.CMD_PAIR)
        self.assertEqual(parsed_payload, payload)

    def test_mtu_fragmentation(self) -> None:
        data = bytes(range(64))
        chunks = provisioner.fragment_ble_packet(data, mtu=20)
        self.assertGreater(len(chunks), 3)
        self.assertTrue(all(len(c) <= 20 for c in chunks))

    def test_wifi_payload_contains_local_creds_and_timezone(self) -> None:
        creds = provisioner.generate_local_credentials()
        raw = provisioner.build_wifi_provisioning_payload("MyIoT", "Pass123", creds, "America/Los_Angeles")
        decoded = json.loads(raw.decode("utf-8"))
        self.assertEqual(decoded["ssid"], "MyIoT")
        self.assertEqual(decoded["pwd"], "Pass123")
        self.assertEqual(decoded["localKey"], creds.local_key)
        self.assertEqual(decoded["devId"], creds.virtual_id)
        self.assertEqual(decoded["tz"], "America/Los_Angeles")

    async def test_async_provision_with_mocked_bleak(self) -> None:
        _FakeBleakClient.written_chunks.clear()
        prov = provisioner.TuyaBleProvisioner(bleak_client_cls=_FakeBleakClient)
        result = await prov.async_provision(
            ble_device="f8:17:2d:ac:84:12",
            ssid="IoT_VLAN",
            password="localpassword",
            verify_lan=False,
        )
        self.assertEqual(len(result.local_key), 16)
        self.assertEqual(len(result.device_id), 22)
        self.assertEqual(result.mac_address, "f8:17:2d:ac:84:12")
        self.assertGreater(len(_FakeBleakClient.written_chunks), 3)


if __name__ == "__main__":
    unittest.main()
