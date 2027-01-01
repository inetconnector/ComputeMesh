"""Exercise NodeOS provenance validation and isolated build-directory protection."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from deploy.appliance.build_nodeos_with_sbom import verify_artifacts

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "a" * 40


def test_artifact_provenance_rejects_changed_bytes(tmp_path):
    artifacts = {}
    for kind, name in (("iso", "computemesh-nodeos-x86_64.iso"),
                       ("img_xz", "computemesh-nodeos-x86_64.img.xz")):
        path = tmp_path / name
        path.write_bytes(kind.encode())
        artifacts[kind] = {"filename": name, "size_bytes": path.stat().st_size,
                           "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    report = {"artifact_kind": "nodeos", "source_commit": COMMIT, "source_clean": True,
              "version": "1.2.3", "artifacts": artifacts}
    (tmp_path / "computemesh-nodeos-x86_64.provenance.json").write_text(json.dumps(report))
    assert len(verify_artifacts(tmp_path, COMMIT, "1.2.3")) == 3
    with pytest.raises(RuntimeError, match="provenance"):
        verify_artifacts(tmp_path, "b" * 40, "1.2.3")
    (tmp_path / "computemesh-nodeos-x86_64.iso").write_bytes(b"bad")
    with pytest.raises(RuntimeError, match="artifact"):
        verify_artifacts(tmp_path, COMMIT, "1.2.3")


def test_explicit_existing_build_directory_is_never_removed(tmp_path):
    directory = tmp_path / "existing"
    directory.mkdir()
    marker = directory / "keep"
    marker.write_text("existing work")
    env = os.environ.copy()
    env["COMPUTEMESH_NODEOS_BUILD_DIR"] = str(directory)
    result = subprocess.run(
        [sys.executable, "-c", ("from deploy.appliance.build_real_live_appliance import "
                               "_cleanup_stale_build_tree; _cleanup_stale_build_tree()")],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "refusing cleanup" in result.stderr
    assert marker.read_text() == "existing work"
