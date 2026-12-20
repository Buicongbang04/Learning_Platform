import base64
import hashlib
import json
from datetime import datetime, timezone

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from testkit import Exercise

ex = Exercise(__file__)
NOW = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)
KEYS = {f"release-{i}": Ed25519PrivateKey.generate() for i in range(3)}
OUTSIDER = Ed25519PrivateKey.generate()
TRUSTED = {kid: key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw) for kid, key in KEYS.items()}
FILES = {"images/api.tar": b"api-image-1.4.2" * 100, "models/llm.gguf": b"weights" * 300, "compose.yaml": b"services: {}\n"}


def manifest(version="1.4.2", expires="2027-03-31T00:00:00+00:00", files=FILES, product="quillo", extra=None):
    data = {"product": product, "version": version, "expires": expires,
            "artifacts": {name: {"sha256": hashlib.sha256(body).hexdigest(), "size": len(body)} for name, body in files.items()}}
    data["artifacts"].update(extra or {})
    return json.dumps(data, indent=2, sort_keys=True).encode()


def sign(raw, signers):
    return [{"key_id": kid, "sig": base64.b64encode(key.sign(raw)).decode()} for kid, key in signers]


def build(tmp_path, raw=None, signers=("release-0", "release-1"), signatures=None, files=FILES):
    raw = manifest() if raw is None else raw
    (tmp_path / "manifest.json").write_bytes(raw)
    sigs = signatures if signatures is not None else sign(raw, [(k, KEYS[k]) for k in signers])
    (tmp_path / "signatures.json").write_text(json.dumps(sigs), encoding="utf-8")
    for name, body in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return tmp_path


def verify(bundle, installed="1.4.1", threshold=2, now=NOW):
    return ex.module("verify_update.py").verify_update(bundle, TRUSTED, threshold, installed, now)


def rejected(bundle, reason, **kwargs):
    module = ex.module("verify_update.py")
    with pytest.raises(module.UpdateRejected) as excinfo:
        verify(bundle, **kwargs)
    assert excinfo.value.reason == reason, f"lý do phải là {reason!r}, đang là {excinfo.value.reason!r}: {excinfo.value}"
    assert isinstance(excinfo.value, ValueError)


def test_valid_bundle_accepted(tmp_path):
    got = verify(build(tmp_path))
    assert got["version"] == "1.4.2" and set(got["artifacts"]) == set(FILES)


def test_three_of_three_also_fine(tmp_path):
    assert verify(build(tmp_path, signers=("release-0", "release-1", "release-2")), threshold=3)["version"] == "1.4.2"


def test_below_threshold(tmp_path):
    rejected(build(tmp_path, signers=("release-0",)), "signature")


def test_same_key_counts_once(tmp_path):
    raw = manifest()
    rejected(build(tmp_path, raw, signatures=sign(raw, [("release-0", KEYS["release-0"])] * 2)), "signature")


def test_untrusted_key_ignored(tmp_path):
    raw = manifest()
    sigs = sign(raw, [("release-0", KEYS["release-0"]), ("release-9", OUTSIDER), ("release-1", OUTSIDER)])
    rejected(build(tmp_path, raw, signatures=sigs), "signature")


def test_garbage_signature_ignored(tmp_path):
    raw = manifest()
    sigs = sign(raw, [("release-0", KEYS["release-0"])]) + [{"key_id": "release-1", "sig": "không-phải-base64"}, "rác"]
    rejected(build(tmp_path, raw, signatures=sigs), "signature")


def test_manifest_edited_after_signing(tmp_path):
    bundle = build(tmp_path)
    raw = (bundle / "manifest.json").read_bytes().replace(b"1.4.2", b"1.4.3")
    (bundle / "manifest.json").write_bytes(raw)
    rejected(bundle, "signature")


def test_mix_and_match_signatures(tmp_path):
    old = manifest(version="1.4.1")
    rejected(build(tmp_path, manifest(), signatures=sign(old, [(k, KEYS[k]) for k in ("release-0", "release-1")])),
             "signature")


def test_signature_checked_before_anything_else(tmp_path):
    raw = manifest(expires="2020-01-01T00:00:00+00:00", version="0.0.1")
    rejected(build(tmp_path, raw, signers=("release-0",)), "signature")


def test_wrong_product(tmp_path):
    rejected(build(tmp_path, manifest(product="other")), "product")


@pytest.mark.parametrize("now", [datetime(2027, 3, 31, tzinfo=timezone.utc), datetime(2028, 1, 1, tzinfo=timezone.utc)])
def test_expired_manifest(tmp_path, now):
    rejected(build(tmp_path), "expired", now=now)


@pytest.mark.parametrize("installed", ["1.4.2", "1.10.0", "2.0.0"])
def test_rollback_refused(tmp_path, installed):
    rejected(build(tmp_path), "rollback", installed=installed)


def test_version_compared_numerically(tmp_path):
    assert verify(build(tmp_path, manifest(version="1.10.0")), installed="1.9.9")["version"] == "1.10.0"


def test_artifact_tampered(tmp_path):
    bundle = build(tmp_path)
    (bundle / "models" / "llm.gguf").write_bytes(b"weights" * 299 + b"evilxyz")
    rejected(bundle, "artifact")


def test_artifact_missing(tmp_path):
    bundle = build(tmp_path)
    (bundle / "compose.yaml").unlink()
    rejected(bundle, "artifact")


def test_extra_file_rejected(tmp_path):
    bundle = build(tmp_path)
    (bundle / "images" / "backdoor.tar").write_bytes(b"x")
    rejected(bundle, "artifact")


def test_path_traversal_name(tmp_path):
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    (tmp_path / "outside.txt").write_bytes(b"x")
    raw = manifest(extra={"../outside.txt": {"sha256": hashlib.sha256(b"x").hexdigest(), "size": 1}})
    rejected(build(bundle, raw), "artifact")


def test_symlink_artifact(tmp_path):
    (tmp_path / "bundle").mkdir()
    bundle = build(tmp_path / "bundle")
    real = tmp_path / "real.yaml"
    real.write_bytes(FILES["compose.yaml"])
    (bundle / "compose.yaml").unlink()
    (bundle / "compose.yaml").symlink_to(real)
    rejected(bundle, "artifact")


def test_absolute_path_name(tmp_path):
    raw = manifest(extra={"/etc/hostname": {"sha256": "0" * 64, "size": 1}})
    rejected(build(tmp_path, raw), "artifact")


def test_short_version_is_format(tmp_path):
    rejected(build(tmp_path, manifest(version="1.4")), "format")


def test_expires_without_timezone_is_format(tmp_path):
    rejected(build(tmp_path, manifest(expires="2027-03-31T00:00:00")), "format")


def test_product_checked_before_expiry(tmp_path):
    rejected(build(tmp_path, manifest(product="other", expires="2020-01-01T00:00:00+00:00")), "product")


def test_signatures_object_is_format(tmp_path):
    raw = manifest()
    by_key = {kid: sig["sig"] for kid, sig in zip(("release-0", "release-1"), sign(raw, [(k, KEYS[k]) for k in ("release-0", "release-1")]))}
    rejected(build(tmp_path, raw, signatures=by_key), "format")


@pytest.mark.parametrize("threshold", [0, 4, True])
def test_bad_threshold(tmp_path, threshold):
    with pytest.raises(ValueError):
        verify(build(tmp_path), threshold=threshold)
