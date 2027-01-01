"""Exercise the actual embedded installer verifier with real signatures and tar files."""
import hashlib
import io
import json
import runpy
import tarfile
from pathlib import Path

import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def verifier(tmp_path):
    script = (ROOT / "deploy/appliance/install.sh").read_text(encoding="utf-8")
    source = script.split('cat > "$WORK_DIR/verify.py" <<\'PY\'\n', 1)[1].split("\nPY\n", 1)[0]
    path = tmp_path / "verify.py"
    path.write_text(source, encoding="utf-8")
    return runpy.run_path(str(path))


def signed_manifest():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    ).hex()
    filename = "computemesh-linux-x86_64.tar.gz"
    data = {"version": "1.2.999", "public_key": public, "platforms": {"linux-x64": {
        "filename": filename, "url": f"https://mesh.inetconnector.com/downloads/{filename}",
        "sha256": "a" * 64, "size_bytes": 123,
    }}}
    data["signature"] = private.sign(json.dumps(data, sort_keys=True).encode()).hex()
    return data, public


def test_real_signature_and_tampering(verifier):
    data, public = signed_manifest()
    version, item = verifier["verify_manifest"](json.dumps(data), (public,))
    assert version == "1.2.999" and item["size_bytes"] == 123
    with pytest.raises(ValueError, match="Untrusted"):
        verifier["verify_manifest"](json.dumps(data))
    data["version"] = "1.2.998"
    with pytest.raises(InvalidSignature):
        verifier["verify_manifest"](json.dumps(data), (public,))
    with pytest.raises(ValueError, match="Duplicate"):
        verifier["verify_manifest"]('{"version":"a","version":"b"}')


def make_archive(path, names):
    with tarfile.open(path, "w:gz") as archive:
        for name in names:
            data = name.encode()
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))


def test_real_archive_hash_and_extraction(verifier, tmp_path):
    archive = tmp_path / "release.tar.gz"
    names = ["requirements-linux.lock", "tools/appliance/hardware_detector.py",
             "services/appliance_dashboard/server.py"]
    make_archive(archive, names)
    item = {"size_bytes": archive.stat().st_size,
            "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}
    verifier["verify_archive"](archive, item)
    target = tmp_path / "stage"
    target.mkdir()
    verifier["unpack_archive"](archive, target)
    assert all((target / name).read_text() == name for name in names)
    with pytest.raises(ValueError, match="SHA-256"):
        verifier["verify_archive"](archive, {**item, "sha256": "0" * 64})
    with pytest.raises(ValueError, match="size"):
        verifier["verify_archive"](archive, {**item, "size_bytes": 1})


@pytest.mark.parametrize("name", ["../outside", "/absolute", "a/../../outside", "a\\\\b", "C:/file"])
def test_rejects_unsafe_entries(verifier, tmp_path, name):
    archive = tmp_path / "unsafe.tar.gz"
    make_archive(archive, [name])
    target = tmp_path / "stage"
    target.mkdir()
    with pytest.raises(ValueError, match="Unsafe"):
        verifier["unpack_archive"](archive, target)
    assert not (tmp_path / "outside").exists()


def test_rejects_links(verifier, tmp_path):
    archive = tmp_path / "link.tar.gz"
    with tarfile.open(archive, "w:gz") as stream:
        entry = tarfile.TarInfo("link")
        entry.type = tarfile.SYMTYPE
        entry.linkname = "/etc"
        stream.addfile(entry)
    target = tmp_path / "stage"
    target.mkdir()
    with pytest.raises(ValueError, match="Unsafe"):
        verifier["unpack_archive"](archive, target)


def test_existing_signed_manifest_and_key_pins(verifier):
    from tools.security.signing_keys import TRUSTED_RELEASE_PUBLIC_KEYS_HEX

    assert set(verifier["TRUSTED_KEYS"]) == set(TRUSTED_RELEASE_PUBLIC_KEYS_HEX)
    version, item = verifier["verify_manifest"]((ROOT / "portal/updates/version.json").read_bytes())
    assert version and item["filename"] == "computemesh-linux-x86_64.tar.gz"
