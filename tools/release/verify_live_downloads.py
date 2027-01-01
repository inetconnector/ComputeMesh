"""Verify deployed release bytes against the signed local release and Git files."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.request import HTTPRedirectHandler, build_opener

HOSTS = ("https://mesh.inetconnector.com", "https://inetconnector.com")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"Unexpected redirect to {newurl}")


def verify_stream(stream, size: int, digest: str) -> None:
    if (type(size) is not int or size < 1 or not isinstance(digest, str)
            or not re.fullmatch(r"[a-f0-9]{64}", digest)):
        raise ValueError("Invalid expected size or SHA-256")
    sha, count = hashlib.sha256(), 0
    while chunk := stream.read(1024 * 1024):
        count += len(chunk)
        if count > size:
            raise ValueError("Response exceeds expected size")
        sha.update(chunk)
    if count != size or sha.hexdigest() != digest:
        raise ValueError(f"Size or SHA-256 mismatch, received {count} bytes")


def verify(root: Path) -> None:
    from tools.release.check_release_sbom import SBOMS
    from tools.security.release_signer import verify_manifest

    manifest_path = root / "portal/updates/version.json"
    if not verify_manifest(manifest_path):
        raise ValueError("Local release manifest signature is invalid")
    manifest = json.loads(manifest_path.read_bytes())
    opener = build_opener(NoRedirect())
    for host in HOSTS:
        for route in ("/updates/version.json", "/downloads/version.json"):
            with opener.open(host + route, timeout=60) as response:
                body = response.read(1024 * 1024 + 1)
            if len(body) > 1024 * 1024 or json.loads(body) != manifest:
                raise ValueError(f"Live manifest differs at {host + route}")
        for item in manifest["platforms"].values():
            filename = item["filename"]
            if (not isinstance(filename, str) or filename in {".", ".."}
                    or not re.fullmatch(r"[A-Za-z0-9_.-]{2,130}", filename)):
                raise ValueError("Unsafe release filename")
            with opener.open(f"{host}/downloads/{filename}", timeout=60) as response:
                verify_stream(response, item["size_bytes"], item["sha256"])
        metadata = [root / "portal/sbom" / name
                    for name in (*SBOMS.values(), "computemesh-suite.cdx.json")]
        metadata.append(root / "portal/security/vex.json")
        for path in metadata:
            content = path.read_bytes()
            route = "/" + path.relative_to(root / "portal").as_posix()
            with opener.open(host + route, timeout=60) as response:
                verify_stream(response, len(content), hashlib.sha256(content).hexdigest())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        verify(args.repo_root.resolve())
    except (OSError, ValueError, KeyError) as exc:
        print(f"LIVE_RELEASE_NO_GO: {exc}", file=sys.stderr)
        return 2
    print("LIVE_RELEASE_BYTES_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
