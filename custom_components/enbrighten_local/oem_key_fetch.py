"""Local Enbrighten OEM key extractor for Home Assistant config_flow."""

from __future__ import annotations

import asyncio
import hashlib
import io
import json
from pathlib import Path
import tarfile
import time
from typing import Any
from urllib import parse as urllib_parse
from urllib import request as urllib_request

GHCR_TOKEN_URL = (
    "https://ghcr.io/token?service=ghcr.io&scope=repository:ctrought/enbrighten2mqtt:pull"
)
GHCR_MANIFEST_URL = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/manifests/latest"
GHCR_MANIFEST_BASE = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/manifests"
GHCR_BLOBS_BASE = "https://ghcr.io/v2/ctrought/enbrighten2mqtt/blobs"

COUNTRY_ENDPOINTS = {
    "1": "https://a1.tuyaus.com/api.json",
    "44": "https://a1.tuyaeu.com/api.json",
    "49": "https://a1.tuyaeu.com/api.json",
    "33": "https://a1.tuyaeu.com/api.json",
    "86": "https://a1.tuyacn.com/api.json",
    "91": "https://a1.tuyain.com/api.json",
}

DEFAULT_OEM_ENDPOINT = "https://a1.tuyaus.com/api.json"


def _bootstrap_oem_credentials_sync(target_path: Path) -> dict[str, Any]:
    """Extract secrets/oem.json from the public enbrighten2mqtt OCI image if missing."""
    if target_path.exists():
        return json.loads(target_path.read_text(encoding="utf-8"))

    with urllib_request.urlopen(GHCR_TOKEN_URL, timeout=15) as resp:  # noqa: S310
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
    with urllib_request.urlopen(req, timeout=15) as resp:  # noqa: S310
        manifest = json.loads(resp.read().decode("utf-8"))

    if "manifests" in manifest:
        digest = manifest["manifests"][0]["digest"]
        headers["Accept"] = (
            "application/vnd.oci.image.manifest.v1+json, "
            "application/vnd.docker.distribution.manifest.v2+json"
        )
        m_req = urllib_request.Request(f"{GHCR_MANIFEST_BASE}/{digest}", headers=headers)
        with urllib_request.urlopen(m_req, timeout=15) as resp:  # noqa: S310
            manifest = json.loads(resp.read().decode("utf-8"))

    for layer in manifest.get("layers", []):
        blob_req = urllib_request.Request(
            f"{GHCR_BLOBS_BASE}/{layer['digest']}",
            headers={"Authorization": f"Bearer {token}"},
        )
        with urllib_request.urlopen(blob_req, timeout=30) as resp:  # noqa: S310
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


def _sign_tuya_mobile_params(params: dict[str, str], secret: str) -> str:
    """Compute Tuya mobile OEM API MD5 signature over sorted key=val pairs."""
    ordered = sorted((k, v) for k, v in params.items() if v != "")
    joined = "||".join(f"{k}={v}" for k, v in ordered)
    return hashlib.md5(f"{joined}||{secret}".encode("utf-8")).hexdigest()  # noqa: S324


def _rsa_encrypt_pkcs1(plaintext: bytes, modulus_int: int, exponent_int: int) -> str:
    """RSA-PKCS1v15 encrypt password using Tuya token public key."""
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

    pub_numbers = rsa.RSAPublicNumbers(e=exponent_int, n=modulus_int)
    pub_key = pub_numbers.public_key()
    cipher = pub_key.encrypt(plaintext, padding.PKCS1v15())
    return cipher.hex()


def _tuya_mobile_post(
    endpoint: str,
    action: str,
    version: str,
    client_id: str,
    secret: str,
    post_data: dict[str, Any] | None = None,
    sid: str = "",
    extra_params: dict[str, str] | None = None,
) -> Any:
    """Execute a signed POST to the Tuya OEM mobile API gateway."""
    ts = str(int(time.time()))
    params: dict[str, str] = {
        "a": action,
        "clientId": client_id,
        "v": version,
        "time": ts,
        "os": "Linux",
        "lang": "en",
    }
    if sid:
        params["sid"] = sid
    if extra_params:
        params.update(extra_params)

    post_json = json.dumps(post_data or {}, separators=(",", ":"))
    sign_params = dict(params)
    if post_data is not None:
        sign_params["postData"] = post_json
    params["sign"] = _sign_tuya_mobile_params(sign_params, secret)

    query = urllib_parse.urlencode(params)
    body = urllib_parse.urlencode({"postData": post_json}).encode("utf-8")
    req = urllib_request.Request(
        f"{endpoint}?{query}",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib_request.urlopen(req, timeout=15) as resp:  # noqa: S310
        payload = json.loads(resp.read().decode("utf-8"))

    if not payload.get("success"):
        err_code = payload.get("errorCode", "UNKNOWN")
        err_msg = payload.get("errorMsg", "Tuya OEM API call failed")
        raise RuntimeError(f"Tuya OEM {action} failed ({err_code}): {err_msg}")
    return payload.get("result")


def parse_oem_devices(raw_devices: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize Tuya OEM device records into {dev_id, name, local_key, product_id}."""
    devices: list[dict[str, Any]] = []
    for item in raw_devices:
        dev_id = item.get("devId") or item.get("id") or ""
        local_key = item.get("localKey") or item.get("local_key") or ""
        if not dev_id or not local_key:
            continue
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
    secret = str(oem_creds.get("secret") or oem_creds.get("client_secret") or "")
    if not client_id or not secret:
        raise ValueError("oem.json must contain client_id and secret")

    endpoint = COUNTRY_ENDPOINTS.get(str(country_code).strip(), DEFAULT_OEM_ENDPOINT)

    # 1. Request RSA login token
    token_res = _tuya_mobile_post(
        endpoint=endpoint,
        action="tuya.m.user.email.token.create",
        version="1.0",
        client_id=client_id,
        secret=secret,
        post_data={"countryCode": str(country_code), "email": email},
    )
    rsa_token = token_res["token"]
    exponent = int(token_res["exponent"])
    modulus = int(token_res["publicKey"], 16) if isinstance(token_res["publicKey"], str) else int(token_res["publicKey"])

    # 2. Encrypt MD5(password) with RSA public key and log in
    pwd_md5 = hashlib.md5(password.encode("utf-8")).hexdigest().encode("utf-8")  # noqa: S324
    encrypted_pwd = _rsa_encrypt_pkcs1(pwd_md5, modulus, exponent)
    login_res = _tuya_mobile_post(
        endpoint=endpoint,
        action="tuya.m.user.email.password.login",
        version="1.0",
        client_id=client_id,
        secret=secret,
        post_data={
            "countryCode": str(country_code),
            "email": email,
            "passwd": encrypted_pwd,
            "token": rsa_token,
        },
    )
    sid = login_res["sid"]
    # Use user's assigned regional domain if returned
    domain_info = login_res.get("domain") or {}
    if isinstance(domain_info, dict) and domain_info.get("mobileApiUrl"):
        endpoint = str(domain_info["mobileApiUrl"]).rstrip("/") + "/api.json"

    # 3. Fetch homes/groups and enumerate devices
    collected: list[dict[str, Any]] = []
    try:
        homes = _tuya_mobile_post(
            endpoint=endpoint,
            action="tuya.m.location.list",
            version="2.1",
            client_id=client_id,
            secret=secret,
            sid=sid,
        )
        for home in homes or []:
            gid = home.get("groupId")
            if gid is None:
                continue
            devs = _tuya_mobile_post(
                endpoint=endpoint,
                action="tuya.m.my.group.device.list",
                version="1.0",
                client_id=client_id,
                secret=secret,
                sid=sid,
                extra_params={"gid": str(gid)},
            )
            if isinstance(devs, list):
                collected.extend(devs)
    except Exception:  # noqa: BLE001
        devs = _tuya_mobile_post(
            endpoint=endpoint,
            action="tuya.m.my.group.device.list",
            version="1.0",
            client_id=client_id,
            secret=secret,
            sid=sid,
        )
        if isinstance(devs, list):
            collected.extend(devs)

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
