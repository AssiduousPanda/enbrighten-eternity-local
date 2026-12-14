"""Unit tests for Enbrighten OEM key extractor."""

from __future__ import annotations

import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from tests.enbrighten_local._loader import load_submodule

oem = load_submodule("oem_key_fetch")


class _FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class TestOemKeyFetch(unittest.TestCase):
    """Verify oem.json bootstrapper, parameter signing, and device parsing."""

    def test_bootstrap_uses_existing_cache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "oem.json"
            cache.write_text(json.dumps({"client_id": "abc", "secret": "xyz"}), encoding="utf-8")
            loaded = oem._bootstrap_oem_credentials_sync(cache)
            self.assertEqual(loaded["client_id"], "abc")
            self.assertEqual(loaded["secret"], "xyz")

    def test_bootstrap_extracts_from_oci_tar_layer(self) -> None:
        tar_buf = io.BytesIO()
        oem_bytes = json.dumps({"client_id": "enbrighten_id", "secret": "enbrighten_sec"}).encode("utf-8")
        with tarfile.open(fileobj=tar_buf, mode="w:gz") as tf:
            info = tarfile.TarInfo("app/secrets/oem.json")
            info.size = len(oem_bytes)
            tf.addfile(info, io.BytesIO(oem_bytes))
        layer_bytes = tar_buf.getvalue()

        def _fake_urlopen(req, timeout=15):
            url = req.full_url if hasattr(req, "full_url") else str(req)
            if "ghcr.io/token" in url:
                return _FakeResponse(json.dumps({"token": "tok123"}).encode("utf-8"))
            if "manifests/latest" in url:
                return _FakeResponse(json.dumps({"layers": [{"digest": "sha256:deadbeef"}]}).encode("utf-8"))
            return _FakeResponse(layer_bytes)

        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "oem.json"
            with patch.object(oem._OPENER, "open", side_effect=_fake_urlopen):
                loaded = oem._bootstrap_oem_credentials_sync(cache)
            self.assertEqual(loaded["client_id"], "enbrighten_id")
            self.assertTrue(cache.exists())

    def test_sign_tuya_oem_request_deterministic(self) -> None:
        sig1 = oem._sign_tuya_oem_request(
            {"a": "thing.m.user.email.password.login", "clientId": "cid", "v": "3.0", "postData": "{}"},
            "hmac_secret",
        )
        sig2 = oem._sign_tuya_oem_request(
            {"v": "3.0", "postData": "{}", "clientId": "cid", "a": "thing.m.user.email.password.login"},
            "hmac_secret",
        )
        self.assertEqual(sig1, sig2)
        self.assertEqual(len(sig1), 64)

    def test_parse_oem_devices(self) -> None:
        parsed = oem.parse_oem_devices(
            [
                {
                    "devId": "eb12345678901234567890",
                    "name": "Eternity Eave Lights",
                    "localKey": "0123456789abcdef",
                    "productId": "gjbaawilaq9bvxrq",
                },
                {"devId": "missing_key"},
            ]
        )
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["dev_id"], "eb12345678901234567890")
        self.assertEqual(parsed[0]["local_key"], "0123456789abcdef")


if __name__ == "__main__":
    unittest.main()
