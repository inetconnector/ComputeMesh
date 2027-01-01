"""Build review-only SBOM candidates from actual local release artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
import tempfile
import zipfile
from pathlib import Path

from tools.release.check_release_sbom import SBOMS, validate_binding
from tools.release.sbom_inventory import (
    android_gradle_inventory,
    android_native_inventory,
    digest,
    iso_inventory,
    linux_dependencies,
    windows_inventory,
)

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "windows-x64": "ComputeMesh-Setup-x64.exe",
    "linux-x64": "computemesh-linux-x86_64.tar.gz",
    "android-apk": "ComputeMesh-Android.apk",
    "android-aab": "ComputeMesh-Android.aab",
    "nodeos-iso": "computemesh-nodeos-x86_64.iso",
    "nodeos-img": "computemesh-nodeos-x86_64.img.xz",
    "nodeos-runtime-x64": "computemesh-nodeos-runtime-x86_64.tar.gz",
}


def artifact_path(directory: Path, entry: dict) -> Path:
    name = entry["filename"]
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{2,130}", name) or name == "..":
        raise ValueError("Invalid artifact filename")
    path = directory / name
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked artifact: {path}")
    if type(entry["size_bytes"]) is not int or path.stat().st_size != entry["size_bytes"]:
        raise ValueError(f"Artifact size mismatch: {name}")
    if digest(path) != entry["sha256"]:
        raise ValueError(f"Artifact SHA-256 mismatch: {name}")
    return path


def draft_entry(directory: Path, name: str) -> dict:
    path = directory / name
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing, empty or linked artifact: {path}")
    return {"filename": name, "size_bytes": path.stat().st_size, "sha256": digest(path)}


def runtime_bom(path: Path, inspection: Path, version: str, platform: str, work: Path) -> dict:
    wanted = {"requirements-linux.lock", "requirements.txt", "computemesh-build-provenance.json"}
    found = {}
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = member.name.removeprefix("computemesh/")
            if name in wanted:
                if name in found or not member.isfile() or member.size > 16 * 1024 * 1024:
                    raise ValueError(f"Invalid runtime input: {member.name}")
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError(f"Unreadable runtime input: {member.name}")
                found[name] = stream.read()
    if set(found) != wanted:
        raise ValueError("Runtime lacks locked inputs or provenance")
    provenance = json.loads(found["computemesh-build-provenance.json"])
    commit = provenance.get("source_commit", "")
    if (not re.fullmatch(r"[0-9a-f]{40}", commit) or provenance.get("version") != version
            or provenance.get("artifact_kind") != platform):
        raise ValueError("Runtime provenance differs from the requested release")
    with tempfile.TemporaryDirectory(dir=work) as temporary:
        directory = Path(temporary)
        for name in ("requirements-linux.lock", "requirements.txt"):
            (directory / name).write_bytes(found[name])
        result = linux_dependencies(json.loads(inspection.read_bytes()),
                                    directory / "requirements-linux.lock", directory / "requirements.txt")
    result["metadata"]["component"]["hashes"] = [{"alg": "SHA-256", "content": digest(path)}]
    result["metadata"]["component"]["properties"].append({"name": "audit:source-commit", "value": commit})
    return result


def android_bom(path: Path, report: Path) -> dict:
    result = android_native_inventory(path, include_code=True)
    result["components"].extend(android_gradle_inventory(report)["components"])
    if path.suffix == ".aab":
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.filename == "base/manifest/AndroidManifest.xml" or re.fullmatch(
                    r"base/dex/classes[0-9]*\.dex", entry.filename
                ):
                    if entry.file_size > 256 * 1024 * 1024:
                        raise ValueError("Oversized Android code entry")
                    result["components"].append({
                        "type": "file", "name": entry.filename, "bom-ref": entry.filename,
                        "hashes": [{"alg": "SHA-256", "content": hashlib.sha256(archive.read(entry)).hexdigest()}],
                    })
    result["metadata"]["component"]["properties"].append({
        "name": "audit:gradle-report-normalized-sha256",
        "value": hashlib.sha256(report.read_text(encoding="utf-8-sig").encode()).hexdigest(),
    })
    return result


def serialized(bom: dict) -> bytes:
    return (json.dumps(bom, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def suite_bom(results: dict[str, dict], version: str, digests: dict[str, str] | None = None) -> dict:
    if set(results) != set(FILES):
        raise ValueError("A suite inventory requires every platform")
    components = []
    for platform, bom in sorted(results.items()):
        root = bom["metadata"]["component"]
        components.append({
            "type": "application", "name": platform, "version": version,
            "bom-ref": f"computemesh:{platform}", "hashes": root["hashes"],
            "properties": [
                {"name": "audit:artifact", "value": FILES[platform]},
                {"name": "audit:platform-sbom-sha256",
                 "value": digests[platform] if digests else hashlib.sha256(serialized(bom)).hexdigest()},
            ],
        })
    return {
        "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
        "metadata": {"component": {"type": "application", "name": "ComputeMesh Suite",
                                    "version": version, "bom-ref": "computemesh:suite",
                                    "properties": [{"name": "audit:status", "value": "review-only-candidate"}]}},
        "components": components,
        "dependencies": [{"ref": "computemesh:suite", "dependsOn": [c["bom-ref"] for c in components]}],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--manifest", type=Path, help="Verify and use an existing signed manifest")
    source.add_argument("--version", help="Inventory unsigned local artifacts for this proposed version")
    parser.add_argument("--artifacts", type=Path)
    parser.add_argument("--platform", choices=FILES, action="append")
    parser.add_argument("--assemble-suite", type=Path, help="Assemble a suite from reviewed platform SBOMs")
    parser.add_argument("--gradle-report", type=Path)
    parser.add_argument("--linux-inspect", type=Path)
    parser.add_argument("--bsdtar", "--iso-tool", dest="bsdtar", default="tar",
                        help="ISO-capable bsdtar/tar or xorriso executable")
    parser.add_argument("--output", type=Path, default=ROOT / "scratch/cra-sbom-review")
    args = parser.parse_args()
    scratch = (ROOT / "scratch").resolve()
    output = args.output.resolve()
    if not output.is_relative_to(scratch) or output == scratch:
        parser.error("Review candidates must be written to a subdirectory of the repository scratch directory")
    if args.manifest:
        from tools.security.release_signer import verify_manifest

        if not verify_manifest(args.manifest):
            parser.error("Manifest signature is invalid")
        manifest = json.loads(args.manifest.read_bytes())
        version = manifest["version"]
    else:
        version = args.version
        manifest = {"platforms": {}}
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        parser.error("Expected a numeric major.minor.patch version")
    if args.assemble_suite:
        if not args.manifest or args.platform or args.artifacts:
            parser.error("--assemble-suite requires --manifest and excludes --platform and --artifacts")
        results, digests = {}, {}
        for platform, filename in SBOMS.items():
            path = args.assemble_suite / filename
            data = path.read_bytes()
            bom = json.loads(data)
            validate_binding(bom, version, manifest["platforms"][platform]["sha256"])
            results[platform] = bom
            digests[platform] = hashlib.sha256(data).hexdigest()
        output.mkdir(parents=True, exist_ok=True)
        (output / "computemesh-suite.cdx.json").write_bytes(serialized(suite_bom(results, version, digests)))
        print("REVIEW_SUITE_CANDIDATE_WRITTEN")
        return 0
    if not args.platform or not args.artifacts:
        parser.error("Artifact inventory requires --platform and --artifacts")
    platforms = set(args.platform)
    if platforms & {"android-apk", "android-aab"} and not args.gradle_report:
        parser.error("Android requires the matching release Gradle report")
    if platforms & {"linux-x64", "nodeos-runtime-x64"} and not args.linux_inspect:
        parser.error("Linux requires pip inspect from the hash-locked environment")
    needed = platforms | ({"nodeos-iso", "nodeos-img"} if platforms & {"nodeos-iso", "nodeos-img"} else set())
    paths = {}
    for platform in sorted(needed):
        entry = (manifest["platforms"][platform] if args.manifest
                 else draft_entry(args.artifacts, FILES[platform]))
        if entry["filename"] != FILES[platform]:
            raise ValueError(f"Unexpected filename for {platform}")
        paths[platform] = artifact_path(args.artifacts, entry)
    output.mkdir(parents=True, exist_ok=True)
    nodeos = (iso_inventory(paths["nodeos-iso"], paths["nodeos-img"], args.bsdtar, output)
              if platforms & {"nodeos-iso", "nodeos-img"} else {})
    results = {}
    for platform in sorted(platforms):
        path = paths[platform]
        if platform == "windows-x64":
            result = windows_inventory(path)
        elif platform in {"linux-x64", "nodeos-runtime-x64"}:
            result = runtime_bom(path, args.linux_inspect, version, platform, output)
        elif platform in {"android-apk", "android-aab"}:
            result = android_bom(path, args.gradle_report)
        else:
            result = nodeos["nodeos-iso-debian" if platform == "nodeos-iso" else "nodeos-img-debian"]
        component = result["metadata"]["component"]
        component["version"] = version
        properties = component.setdefault("properties", [])
        properties[:] = [p for p in properties if p["name"] not in {"audit:status", "audit:artifact"}]
        properties.extend([
            {"name": "audit:status", "value": "review-only-candidate"},
            {"name": "audit:artifact", "value": path.name},
            {"name": "audit:review-required", "value": "Verify source provenance, completeness, licenses, "
             "native components and vulnerability assessment before release."},
        ])
        results[platform] = result
    if {"linux-x64", "nodeos-runtime-x64"} <= results.keys():
        commits = [{p["value"] for p in results[platform]["metadata"]["component"]["properties"]
                    if p["name"] == "audit:source-commit"} for platform in ("linux-x64", "nodeos-runtime-x64")]
        if commits[0] != commits[1]:
            raise ValueError("Linux and NodeOS runtime source commits differ")
    for platform, result in results.items():
        (output / SBOMS[platform]).write_bytes(serialized(result))
    if set(results) == set(FILES):
        (output / "computemesh-suite.cdx.json").write_bytes(serialized(suite_bom(results, version)))
    print(f"REVIEW_CANDIDATES_WRITTEN: {len(results)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
