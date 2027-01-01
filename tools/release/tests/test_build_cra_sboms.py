"""Verify local artifact inventory and rejection of unreviewed output."""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest
from tools.release.build_cra_sboms import artifact_path, runtime_bom, serialized, suite_bom
from tools.release.check_release_sbom import SBOMS, validate_binding, validate_suite
from tools.release.sbom_inventory import linux_dependencies

ROOT = Path(__file__).resolve().parents[3]


def test_artifact_bytes_are_checked(tmp_path):
    artifact = tmp_path / "artifact.bin"
    artifact.write_bytes(b"artifact bytes")
    entry = {"filename": artifact.name, "size_bytes": artifact.stat().st_size,
             "sha256": hashlib.sha256(artifact.read_bytes()).hexdigest()}
    assert artifact_path(tmp_path, entry) == artifact
    with pytest.raises(ValueError, match="SHA-256"):
        artifact_path(tmp_path, {**entry, "sha256": "0" * 64})
    with pytest.raises(ValueError, match="filename"):
        artifact_path(tmp_path, {**entry, "filename": "../artifact.bin"})


def test_draft_android_inventory_is_never_release_approved():
    import tempfile

    scratch = ROOT / "scratch"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as temporary:
        work = Path(temporary)
        artifact = work / "ComputeMesh-Android.apk"
        with zipfile.ZipFile(artifact, "w") as archive:
            archive.writestr("AndroidManifest.xml", b"manifest")
            archive.writestr("classes.dex", b"dex")
        report = work / "gradle.txt"
        report.write_text("releaseRuntimeClasspath - runtime\n+--- org.example:library:1.2.3\nBUILD SUCCESSFUL\n",
                          encoding="utf-8")
        output = work / "review"
        subprocess.run([sys.executable, "-m", "tools.release.build_cra_sboms", "--version", "1.2.3",
                        "--artifacts", str(work), "--platform", "android-apk", "--gradle-report", str(report),
                        "--output", str(output)], cwd=ROOT, check=True)
        bom = json.loads((output / "computemesh-android.cdx.json").read_bytes())
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        assert bom["metadata"]["component"]["hashes"][0]["content"] == digest
        assert any(c.get("purl") == "pkg:maven/org.example/library@1.2.3" for c in bom["components"])
        with pytest.raises(ValueError, match="review candidate"):
            validate_binding(bom, "1.2.3", digest)


def test_runtime_inventory_checks_provenance_and_hash_lock(tmp_path):
    lock = f"qrcode==8.2 \\\n    --hash=sha256:{'a' * 64}\n"
    direct = b"qrcode==8.2\n"
    provenance = {"source_commit": "a" * 40, "version": "1.2.3", "artifact_kind": "linux-x64"}
    archive_path = tmp_path / "runtime.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for name, data in {"requirements-linux.lock": lock.encode(), "requirements.txt": direct,
                           "computemesh-build-provenance.json": json.dumps(provenance).encode()}.items():
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
    inspection = tmp_path / "inspect.json"
    inspection.write_text(json.dumps({
        "environment": {"sys_platform": "linux", "platform_machine": "x86_64", "python_full_version": "3.14.4"},
        "installed": [{"metadata": {"name": "qrcode", "version": "8.2"}},
                      {"metadata": {"name": "pip", "version": "26.0"}}],
    }), encoding="utf-8")
    result = runtime_bom(archive_path, inspection, "1.2.3", "linux-x64", tmp_path)
    assert result["components"][0]["name"] == "qrcode"
    assert result["metadata"]["component"]["hashes"] == [
        {"alg": "SHA-256", "content": hashlib.sha256(archive_path.read_bytes()).hexdigest()}
    ]
    with pytest.raises(ValueError, match="provenance"):
        runtime_bom(archive_path, inspection, "1.2.4", "linux-x64", tmp_path)
    lock_path, direct_path = tmp_path / "lock", tmp_path / "direct"
    lock_path.write_text("qrcode==8.2\n", encoding="utf-8")
    direct_path.write_bytes(direct)
    with pytest.raises(ValueError, match="Missing SHA-256"):
        linux_dependencies(json.loads(inspection.read_bytes()), lock_path, direct_path)


def test_suite_binds_exact_platform_sbom_bytes(tmp_path):
    directory = tmp_path / "portal/sbom"
    directory.mkdir(parents=True)
    results, platforms = {}, {}
    for platform, filename in SBOMS.items():
        digest = hashlib.sha256(platform.encode()).hexdigest()
        platforms[platform] = {"sha256": digest}
        results[platform] = {"metadata": {"component": {"hashes": [{"alg": "SHA-256", "content": digest}]}}}
        (directory / filename).write_bytes(serialized(results[platform]))
    manifest = {"version": "1.2.3", "platforms": platforms}
    suite = suite_bom(results, "1.2.3")
    with pytest.raises(ValueError, match="review candidate"):
        validate_suite(suite, tmp_path, manifest)
    suite["metadata"]["component"].pop("properties")
    validate_suite(suite, tmp_path, manifest)
    (directory / SBOMS["windows-x64"]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="platform SBOM hash"):
        validate_suite(suite, tmp_path, manifest)
