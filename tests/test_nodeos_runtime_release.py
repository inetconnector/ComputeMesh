"""Verify NodeOS runtime packaging with real tar archives."""
import io
import json
import tarfile

import pytest
from tools.build_all_releases import (
    ReleaseBuildError,
    _generated_installer_matches,
    build_nodeos_runtime,
)


def linux_archive(path, commit):
    provenance = {"schema_version": 1, "artifact_kind": "linux-x64",
                  "source_commit": commit, "version": "1.2.999"}
    with tarfile.open(path, "w:gz") as archive:
        for name, data in (
            ("requirements-linux.lock", b"package==1.0"),
            ("services/app.py", b"print('actual source')\n"),
            ("computemesh-build-provenance.json", json.dumps(provenance).encode()),
        ):
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))


def test_runtime_preserves_source_and_binds_provenance(tmp_path):
    source, output = tmp_path / "linux.tar.gz", tmp_path / "nodeos.tar.gz"
    expected = {"schema_version": 1, "source_commit": "a" * 40, "version": "1.2.999"}
    linux_archive(source, expected["source_commit"])
    build_nodeos_runtime(source, output, expected)
    first = output.read_bytes()
    build_nodeos_runtime(source, output, expected)
    assert output.read_bytes() == first
    with tarfile.open(output, "r:gz") as archive:
        assert archive.extractfile("computemesh/services/app.py").read() == b"print('actual source')\n"
        marker = json.load(archive.extractfile("computemesh/computemesh-build-provenance.json"))
    assert marker == {**expected, "artifact_kind": "nodeos-runtime-x64"}


def test_runtime_rejects_stale_source_without_replacing_output(tmp_path):
    source, output = tmp_path / "linux.tar.gz", tmp_path / "nodeos.tar.gz"
    linux_archive(source, "a" * 40)
    output.write_bytes(b"existing release")
    expected = {"schema_version": 1, "source_commit": "b" * 40, "version": "1.2.999"}
    with pytest.raises(ReleaseBuildError, match="provenance"):
        build_nodeos_runtime(source, output, expected)
    assert output.read_bytes() == b"existing release"


def test_only_exact_generated_installer_is_allowed(tmp_path):
    source = tmp_path / "deploy/appliance/install.sh"
    copied = tmp_path / "portal/downloads/install.sh"
    source.parent.mkdir(parents=True)
    copied.parent.mkdir(parents=True)
    source.write_bytes(b"installer source")
    copied.write_bytes(b"installer source")
    assert _generated_installer_matches(tmp_path, " M portal/downloads/install.sh\n")
    assert not _generated_installer_matches(tmp_path, "M  portal/downloads/install.sh\n")
    assert not _generated_installer_matches(tmp_path, " M portal/downloads/install.sh\n M config.py\n")
    copied.write_bytes(b"modified")
    assert not _generated_installer_matches(tmp_path, " M portal/downloads/install.sh\n")
