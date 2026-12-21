import base64
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

VERSION = re.compile(r"\d+\.\d+\.\d+")
SAFE_NAME = re.compile(r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*")


class UpdateRejected(ValueError):
    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason


def _version(text, where: str) -> tuple[int, ...]:
    if not isinstance(text, str) or not VERSION.fullmatch(text):
        raise UpdateRejected("format", f"{where} không phải phiên bản X.Y.Z")
    return tuple(int(part) for part in text.split("."))


def _valid_signers(raw: bytes, signatures, trusted: dict[str, bytes]) -> set[str]:
    signers = set()
    for entry in signatures:
        if not isinstance(entry, dict) or entry.get("key_id") not in trusted:
            continue
        try:
            signature = base64.b64decode(entry.get("sig", ""), validate=True)
            Ed25519PublicKey.from_public_bytes(trusted[entry["key_id"]]).verify(signature, raw)
        except (InvalidSignature, ValueError, TypeError):
            continue
        signers.add(entry["key_id"])
    return signers


def verify_update(bundle: Path, trusted: dict[str, bytes], threshold: int, installed: str, now: datetime,
                  product: str = "quillo") -> dict:
    bundle = Path(bundle)
    if isinstance(threshold, bool) or not isinstance(threshold, int) or not 1 <= threshold <= len(trusted):
        raise ValueError(f"threshold phải trong 1 … {len(trusted)}")
    try:
        raw = (bundle / "manifest.json").read_bytes()
        signatures = json.loads((bundle / "signatures.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise UpdateRejected("format", f"không đọc được manifest hay chữ ký ({error})") from None
    if not isinstance(signatures, list):
        raise UpdateRejected("format", "signatures.json phải là list")
    signers = _valid_signers(raw, signatures, trusted)
    if len(signers) < threshold:
        raise UpdateRejected("signature", f"{len(signers)} chữ ký hợp lệ từ khoá tin cậy khác nhau, cần {threshold}")
    try:
        manifest = json.loads(raw)
    except ValueError:
        raise UpdateRejected("format", "manifest không phải JSON") from None
    if not isinstance(manifest, dict) or manifest.get("product") != product:
        raise UpdateRejected("product", f"manifest không phải của {product}")
    try:
        expires = datetime.fromisoformat(manifest.get("expires", ""))
    except (TypeError, ValueError):
        raise UpdateRejected("format", "expires không phải thời điểm ISO 8601") from None
    if expires.tzinfo is None:
        raise UpdateRejected("format", "expires phải có múi giờ")
    if now >= expires:
        raise UpdateRejected("expired", f"manifest hết hạn lúc {manifest['expires']}")
    if _version(manifest.get("version"), "version") <= _version(installed, "installed"):
        raise UpdateRejected("rollback", f"{manifest.get('version')} không mới hơn bản đang cài {installed}")
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict) or not artifacts:
        raise UpdateRejected("format", "manifest không có artifacts")
    for name, meta in artifacts.items():
        if not isinstance(name, str) or not SAFE_NAME.fullmatch(name) or ".." in name.split("/"):
            raise UpdateRejected("artifact", f"tên tệp lạ: {name!r}")
        path = bundle / name
        if not isinstance(meta, dict) or not path.is_file() or path.is_symlink():
            raise UpdateRejected("artifact", f"thiếu {name}")
        data = path.read_bytes()
        if len(data) != meta.get("size") or hashlib.sha256(data).hexdigest() != meta.get("sha256"):
            raise UpdateRejected("artifact", f"{name} sai kích thước hay sha256")
    listed = {"manifest.json", "signatures.json", *artifacts}
    extra = sorted(p.relative_to(bundle).as_posix() for p in bundle.rglob("*") if p.is_file()
                   and p.relative_to(bundle).as_posix() not in listed)
    if extra:
        raise UpdateRejected("artifact", f"tệp không có trong manifest: {extra[:3]}")
    return manifest
