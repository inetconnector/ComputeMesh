"""Check release SBOM identity against the signed artifact manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SBOMS = {
    "windows-x64": "computemesh-desktop-win-x64.cdx.json",
    "linux-x64": "computemesh-linux-x86_64.cdx.json",
    "android-apk": "computemesh-android.cdx.json",
    "android-aab": "computemesh-android-aab.cdx.json",
    "nodeos-iso": "computemesh-nodeos-community.cdx.json",
    "nodeos-img": "computemesh-nodeos-img.cdx.json",
    "nodeos-runtime-x64": "computemesh-nodeos-runtime.cdx.json",
}


def reject_review_candidate(component: dict) -> None:
    if any(p.get("name") == "audit:status" and
           p.get("value", "").lower() in {"review-only-candidate", "preliminary", "preliminary-local-candidate"}
           for p in component.get("properties", [])):
        raise ValueError("A review candidate cannot be published as a release SBOM")


def validate_binding(bom: dict, version: str, digest: str) -> None:
    if bom.get("bomFormat") != "CycloneDX" or bom.get("specVersion") != "1.6":
        raise ValueError("Expected a CycloneDX 1.6 SBOM")
    component = bom["metadata"]["component"]
    reject_review_candidate(component)
    if component.get("version") != version:
        raise ValueError("SBOM version differs from release")
    hashes = [h["content"] for h in component.get("hashes", []) if h.get("alg") == "SHA-256"]
    if hashes != [digest]:
        raise ValueError("SBOM artifact SHA-256 differs from signed manifest")
    if not any(c.get("type") == "library" and c.get("name") and c.get("version")
               for c in bom.get("components", [])):
        raise ValueError("SBOM has no versioned library components")


def validate_suite(suite: dict, root: Path, manifest: dict) -> None:
    if suite.get("bomFormat") != "CycloneDX" or suite.get("specVersion") != "1.6":
        raise ValueError("Expected a CycloneDX 1.6 suite SBOM")
    component = suite["metadata"]["component"]
    reject_review_candidate(component)
    if component.get("version") != manifest["version"]:
        raise ValueError("Suite SBOM does not match the release")
    entries = suite.get("components", [])
    by_name = {entry["name"]: entry for entry in entries}
    if len(by_name) != len(entries) or set(by_name) != set(SBOMS):
        raise ValueError("Suite SBOM must contain each release platform exactly once")
    for platform, filename in SBOMS.items():
        entry = by_name[platform]
        if entry.get("version") != manifest["version"]:
            raise ValueError(f"Suite platform version differs for {platform}")
        hashes = [h["content"] for h in entry.get("hashes", []) if h.get("alg") == "SHA-256"]
        if hashes != [manifest["platforms"][platform]["sha256"]]:
            raise ValueError(f"Suite artifact hash differs for {platform}")
        properties = [p["value"] for p in entry.get("properties", [])
                      if p.get("name") == "audit:platform-sbom-sha256"]
        expected = hashlib.sha256((root / "portal/sbom" / filename).read_bytes()).hexdigest()
        if properties != [expected]:
            raise ValueError(f"Suite platform SBOM hash differs for {platform}")


def check(root: Path) -> None:
    from tools.security.release_signer import verify_manifest

    manifest_path = root / "portal/updates/version.json"
    if not verify_manifest(manifest_path):
        raise ValueError("Release manifest signature is invalid")
    manifest = json.loads(manifest_path.read_bytes())
    paths = [f"portal/sbom/{name}" for name in (*SBOMS.values(), "computemesh-suite.cdx.json")]
    tracked = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *paths],
                             capture_output=True, check=True).stdout.decode().split("\0")
    missing = set(paths) - set(tracked)
    if missing:
        raise ValueError(f"Release SBOM files must be tracked in Git: {', '.join(sorted(missing))}")
    for platform, filename in SBOMS.items():
        path = root / "portal/sbom" / filename
        try:
            validate_binding(json.loads(path.read_bytes()), manifest["version"],
                             manifest["platforms"][platform]["sha256"])
        except (OSError, ValueError, KeyError) as exc:
            raise ValueError(f"{platform}: {exc}") from exc
    suite = json.loads((root / "portal/sbom/computemesh-suite.cdx.json").read_bytes())
    validate_suite(suite, root, manifest)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        check(args.repo_root.resolve())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"RELEASE_SBOM_NO_GO: {exc}", file=sys.stderr)
        return 2
    print("RELEASE_SBOM_BINDINGS_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
