"""Exercise download retention against real files."""
from pathlib import Path

import pytest
from tools.release.check_download_retention import check


def test_retention_accepts_identical_binary_and_updated_metadata(tmp_path: Path):
    source, destination = tmp_path / "source", tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "image.iso").write_bytes(b"release image")
    (destination / "image.iso").write_bytes(b"release image")
    (source / "version.json").write_text("new", encoding="utf-8")
    (destination / "version.json").write_text("old", encoding="utf-8")
    (source / "new.apk").write_bytes(b"new")
    (destination / "previous.iso").write_bytes(b"retained")
    check(source, [destination], {"image.iso", "version.json", "new.apk"})
    assert (destination / "previous.iso").read_bytes() == b"retained"
    assert (destination / "version.json").read_text(encoding="utf-8") == "old"


def test_retention_rejects_different_existing_binary(tmp_path: Path):
    source, destination = tmp_path / "source", tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "image.iso").write_bytes(b"new")
    (destination / "image.iso").write_bytes(b"old")
    with pytest.raises(ValueError, match="Existing download differs"):
        check(source, [destination], {"image.iso"})
    assert (destination / "image.iso").read_bytes() == b"old"


def test_retention_rejects_destination_symlink(tmp_path: Path):
    source, destination = tmp_path / "source", tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "image.iso").write_bytes(b"new")
    target = tmp_path / "outside"
    target.write_bytes(b"outside")
    try:
        (destination / "image.iso").symlink_to(target)
    except OSError:
        pytest.skip("Symlink creation is unavailable")
    with pytest.raises(ValueError, match="Symlink"):
        check(source, [destination], {"image.iso"})
    assert target.read_bytes() == b"outside"


def test_retention_rejects_unlisted_source_files(tmp_path: Path):
    source, destination = tmp_path / "source", tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "unlisted.exe").write_bytes(b"unexpected")
    with pytest.raises(ValueError, match="Unlisted source"):
        check(source, [destination], {"approved.exe"})
    assert not list(destination.iterdir())
