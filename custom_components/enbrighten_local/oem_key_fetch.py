"""Local Enbrighten OEM key extractor for Home Assistant config_flow."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import io
import json
from pathlib import Path
import tarfile
import time
from typing import Any
from urllib import parse as urllib_parse
from urllib import request as urllib_request
import uuid

GHCR_TOKEN_URL = (
    "https://ghcr.io/token?service=ghcr.io&scope=repository:ctrought/enbrighten2mqtt:pull"
)
GHCR_MANIFEST_URL = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/manifests/latest"
GHCR_MANIFEST_BASE = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/manifests"
GHCR_BLOBS_BASE = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/blobs"

SIGN_KEYS = frozenset(
    {
        "a", "v", "lat", "lon", "lang", "deviceId", "appVersion", "ttid",
        "isH5", "h5Token", "os", "clientId", "postData", "time", "requestId",
        "et", "n4h5", "sid", "chKey", "sp",
    }
)

_DEVICE_LIST_APIS = (
    ("m.life.my.group.device.list", "2.2", lambda gid: {"gid": gid}),
    ("m.life.app.smart.local.device.list", "1.1", lambda gid: {"homeId": gid, "groupType": "homeGroup"}),
    ("thing.m.location.dashboard.list", "3.1", lambda gid: {"gid": gid, "limit": 100, "options": "{}", "lat": "0", "lon": "0"}),
)


class _NoAuthRedirectHandler(urllib_request.HTTPRedirectHandler):
    """Strip Authorization header when following cross-origin CDN redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is not None and "Authorization" in new_req.headers:
            del new_req.headers["Authorization"]
        return new_req


_OPENER = urllib_request.build_opener(_NoAuthRedirectHandler())


def _bootstrap_oem_credentials_sync(target_path: Path) -> dict[str, Any]:
    """Extract secrets/oem.json from the public enbrighten2mqtt OCI image if missing."""
    if target_path.exists():
        return json.loads(target_path.read_text(encoding="utf-8"))

    with _OPENER.open(GHCR_TOKEN_URL, timeout=15) as resp:  # noqa: S310
        tok_data = json.loads(resp.read().decode("utf-8"))
    token = tok_data["token"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": (
            "application/vnd.oci.image.index.v1+json, "
            "application/vnd.docker.distribution.manifest.v2+json"
        ),
    }

    req = urllib_request.Request(GHCR_MANIFEST_URL, headers=headers)
    with _OPENER.open(req, timeout=15) as resp:  # noqa: S310
        manifest = json.loads(resp.read().decode("utf-8"))

    if "manifests" in manifest:
        candidates = [
            m
            for m in manifest["manifests"]
            if (m.get("platform") or {}).get("os") == "linux"
        ] or manifest["manifests"]
        digest = candidates[0]["digest"]
        headers["Accept"] = (
            "application/vnd.oci.image.manifest.v1+json, "
            "application/vnd.docker.distribution.manifest.v2+json"
        )
        m_req = urllib_request.Request(f"{GHCR_MANIFEST_BASE}/{digest}", headers=headers)
        with _OPENER.open(m_req, timeout=15) as resp:  # noqa: S310
            manifest = json.loads(resp.read().decode("utf-8"))

    # Search smallest layers first so we hit the tiny app layer in <1s without pulling base OS layers
    layers = sorted(manifest.get("layers", []), key=lambda layer: layer.get("size", 10**9))
    for layer in layers:
        blob_req = urllib_request.Request(
            f"{GHCR_BLOBS_BASE}/{layer['digest']}",
            headers={"Authorization": f"Bearer {token}"},
        )
        with _OPENER.open(blob_req, timeout=30) as resp:  # noqa: S310
            blob_bytes = resp.read()
        try:
            with tarfile.open(fileobj=io.BytesIO(blob_bytes), mode="r:gz") as tf:
                for member in tf.getmembers():
                    clean_name = member.name.lstrip("./")
                    if clean_name == "secrets/oem.json" or clean_name.endswith("/secrets/oem.json"):
                        extracted = tf.extractfile(member)
                        if extracted is not None:
                            raw_bytes = extracted.read()
                            target_path.parent.mkdir(parents=True, exist_ok=True)
                            target_path.write_bytes(raw_bytes)
                            return json.loads(raw_bytes.decode("utf-8"))
        except tarfile.TarError:
            continue

    raise RuntimeError("Unable to locate secrets/oem.json in container registry layers.")


def _post_data_sign(post_data: str) -> str:
    """Compute ThingApiSignManager swapped MD5 hex of postData."""
    s = hashlib.md5(post_data.encode("utf-8")).hexdigest()  # noqa: S324
    return s[8:16] + s[0:8] + s[24:32] + s[16:24]


def _sign_tuya_oem_request(params: dict[str, str], hmac_key: str) -> str:
    """Compute Thing SDK 6.11.0 HMAC-SHA256 signature over sorted SIGN_KEYS."""
    parts: list[str] = []
    for key in sorted(params.keys()):
        if key not in SIGN_KEYS:
            continue
        val = params[key]
        if val is None or val == "":
            continue
        if key == "postData":
            val = _post_data_sign(str(val))
        parts.append(f"{key}={val}")
    sts = "||".join(parts)
    return hmac.new(hmac_key.encode("utf-8"), sts.encode("utf-8"), hashlib.sha256).hexdigest()


def _rsa_encrypt_pkcs1(plaintext: str, public_key_dec: str, exponent_dec: str) -> str:
    """RSA-PKCS1v15 encrypt using base-10 decimal modulus/exponent from username.token.get."""
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

    n = int(public_key_dec, 10)
    e = int(exponent_dec, 10)
    pub_key = rsa.RSAPublicNumbers(e=e, n=n).public_key()
    cipher = pub_key.encrypt(plaintext.encode("utf-8"), padding.PKCS1v15())
    return cipher.hex()


def _tuya_oem_call(
    host: str,
    action: str,
    version: str,
    client_id: str,
    hmac_key: str,
    ttid: str,
    ch_key: str,
    device_id: str,
    data: dict[str, Any] | None = None,
    sid: str = "",
) -> Any:
    """Execute a signed POST to the Enbrighten Thing OEM mobile gateway."""
    params: dict[str, str] = {
        "a": action,
        "v": version,
        "clientId": client_id,
        "os": "Android",
        "lang": "en",
        "ttid": ttid,
        "deviceId": device_id,
        "appVersion": "1.2.6",
        "sdkVersion": "6.11.0",
        "time": str(int(time.time())),
        "requestId": str(uuid.uuid4()),
        "et": "0",
        "chKey": ch_key,
        "cp": "gzip",
        "deviceCoreVersion": "6.11.0",
        "appRnVersion": "5.99",
        "osSystem": "14",
        "platform": "Home Assistant",
        "nd": "1",
    }
    if data is not None:
        params["postData"] = json.dumps(data, separators=(",", ":"))
    if sid:
        params["sid"] = sid
    params["sign"] = _sign_tuya_oem_request(params, hmac_key)

    encoded = urllib_parse.urlencode(params).encode("utf-8")
    req = urllib_request.Request(
        f"https://{host}/api.json",
        data=encoded,
        headers={
            "User-Agent": "TY-UA=APP/Android/1.2.6/SDK/6.11.0",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    with _OPENER.open(req, timeout=15) as resp:  # noqa: S310
        body = json.loads(resp.read().decode("utf-8"))

    if not body.get("success", False):
        err_code = body.get("errorCode", "UNKNOWN")
        err_msg = body.get("errorMsg") or body
        raise RuntimeError(f"Enbrighten OEM {action} failed ({err_code}): {err_msg}")
    return body.get("result", body)


def _extract_device_list(resp: Any) -> list[dict[str, Any]]:
    if isinstance(resp, list):
        return [x for x in resp if isinstance(x, dict)]
    if isinstance(resp, dict):
        for key in ("deviceList", "devices", "list", "datas", "data"):
            val = resp.get(key)
            if isinstance(val, list) and val and isinstance(val[0], dict):
                return val
    return []


def parse_oem_devices(raw_devices: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize Tuya OEM device records into {dev_id, name, local_key, product_id}."""
    devices: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_devices:
        dev_id = item.get("devId") or item.get("id") or ""
        local_key = item.get("localKey") or item.get("local_key") or ""
        if not dev_id or not local_key or dev_id in seen:
            continue
        seen.add(dev_id)
        devices.append(
            {
                "dev_id": dev_id,
                "name": item.get("name") or f"Enbrighten ({dev_id})",
                "local_key": local_key,
                "product_id": item.get("productId") or "",
                "uuid": item.get("uuid") or "",
            }
        )
    return devices


def fetch_devices_with_oem_creds(
    email: str,
    password: str,
    country_code: str,
    oem_creds: dict[str, Any],
) -> list[dict[str, Any]]:
    """Authenticate with Enbrighten email/password using oem.json and list devices."""
    client_id = str(oem_creds.get("client_id") or oem_creds.get("clientId") or "")
    hmac_key = str(oem_creds.get("hmac_key") or "")
    if not client_id or not hmac_key:
        raise ValueError("oem.json must contain client_id and hmac_key")

    host = str(oem_creds.get("api_region_host") or "a1-us.iotbing.com")
    ttid = str(oem_creds.get("ttid") or "enbrightensmart")
    ch_key = str(oem_creds.get("ch_key") or "")
    device_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
    cc = str(country_code or oem_creds.get("country_code") or "1").strip()

    # 1. Request RSA login token via thing.m.user.username.token.get
    tok = _tuya_oem_call(
        host=host,
        action="thing.m.user.username.token.get",
        version="2.0",
        client_id=client_id,
        hmac_key=hmac_key,
        ttid=ttid,
        ch_key=ch_key,
        device_id=device_id,
        data={"countryCode": cc, "username": email, "isUid": False},
    )
    rsa_token = tok["token"]
    enc_pw = _rsa_encrypt_pkcs1(
        hashlib.md5(password.encode("utf-8")).hexdigest(),  # noqa: S324
        str(tok["publicKey"]),
        str(tok["exponent"]),
    )

    # 2. Authenticate via thing.m.user.email.password.login
    login_res = _tuya_oem_call(
        host=host,
        action="thing.m.user.email.password.login",
        version="3.0",
        client_id=client_id,
        hmac_key=hmac_key,
        ttid=ttid,
        ch_key=ch_key,
        device_id=device_id,
        data={
            "countryCode": cc,
            "email": email,
            "passwd": enc_pw,
            "options": '{"group": 1}',
            "token": rsa_token,
            "ifencrypt": 1,
        },
    )
    sid = login_res.get("sid")
    if not sid:
        raise RuntimeError("Enbrighten OEM login returned no session ID (sid)")

    # 3. Fetch homes and enumerate devices
    homes_res = _tuya_oem_call(
        host=host,
        action="m.life.home.space.list",
        version="1.0",
        client_id=client_id,
        hmac_key=hmac_key,
        ttid=ttid,
        ch_key=ch_key,
        device_id=device_id,
        sid=sid,
    )
    homes = (
        homes_res
        if isinstance(homes_res, list)
        else homes_res.get("list", homes_res.get("spaceList", homes_res.get("datas", [])))
    )

    collected: list[dict[str, Any]] = []
    for home in homes or []:
        gid = home.get("gid") or home.get("groupId") or home.get("id")
        if gid is None:
            continue
        for action, ver, build_data in _DEVICE_LIST_APIS:
            try:
                res = _tuya_oem_call(
                    host=host,
                    action=action,
                    version=ver,
                    client_id=client_id,
                    hmac_key=hmac_key,
                    ttid=ttid,
                    ch_key=ch_key,
                    device_id=device_id,
                    data=build_data(gid),
                    sid=sid,
                )
                items = _extract_device_list(res)
                if items:
                    collected.extend(items)
                    break
            except Exception:  # noqa: BLE001
                continue

    return parse_oem_devices(collected)


async def async_fetch_enbrighten_devices(
    email: str,
    password: str,
    country_code: str = "1",
    oem_cache_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Authenticate against Enbrighten Tuya OEM API and return device dicts with local_key."""
    cache_file = oem_cache_path or (Path(__file__).parent / "oem.json")
    loop = asyncio.get_running_loop()
    oem_creds = await loop.run_in_executor(
        None, _bootstrap_oem_credentials_sync, cache_file
    )
    return await loop.run_in_executor(
        None,
        fetch_devices_with_oem_creds,
        email,
        password,
        country_code,
        oem_creds,
    )
