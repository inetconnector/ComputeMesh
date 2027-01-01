"""Verify that a portal sync cannot replace existing release downloads."""
from __future__ import annotations

import argparse
import filecmp
import json
import os
from pathlib import Path

# Explicitly mutable portal content, excluding release installers and OS images.
MUTABLE_METADATA = frozenset({
    "index.html", "install.sh", "version.json", "ComputeMesh-Android.json",
    "computemesh-nodeos-x86_64.provenance.json", "test_compumesh_gen.jpg",
})


def check(source: Path, destinations: list[Path], allowed: set[str]) -> None:
    if source.is_symlink() or not source.is_dir():
        raise ValueError(f"Invalid source directory: {source}")
    files = []
    for parent, directories, names in os.walk(source, followlinks=False):
        for name in directories + names:
            path = Path(parent) / name
            if path.is_symlink():
                raise ValueError(f"Symlink in source downloads: {path}")
        files.extend((Path(parent) / name).relative_to(source) for name in names)
    if not files:
        raise ValueError("Source downloads are empty")
    for relative in files:
        if relative.as_posix() not in allowed:
            raise ValueError(f"Unlisted source download: {relative}")
        if not (source / relative).is_file():
            raise ValueError(f"Source download is not a regular file: {relative}")
    for destination in destinations:
        if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
            raise ValueError(f"Invalid destination: {destination}")
        for relative in files:
            target = destination / relative
            for parent in (target, *target.parents):
                if parent.is_symlink():
                    raise ValueError(f"Symlink in destination downloads: {parent}")
                if parent == destination:
                    break
            if not target.exists():
                continue
            if not target.is_file():
                raise ValueError(f"Destination is not a regular file: {target}")
            if relative.as_posix() not in MUTABLE_METADATA and not filecmp.cmp(
                source / relative, target, shallow=False
            ):
                raise ValueError(
                    f"Existing download differs: {target}. Preserve and stage the "
                    "approved release through the authorized artifact process first."
                )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("source", type=Path)
    parser.add_argument("destinations", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_bytes())
        allowed = {item["filename"] for item in manifest["platforms"].values()} | MUTABLE_METADATA
        check(args.source, args.destinations, allowed)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"DOWNLOAD_RETENTION_NO_GO: {exc}\n")
    print("DOWNLOAD_RETENTION_PASS")


if __name__ == "__main__":
    main()
