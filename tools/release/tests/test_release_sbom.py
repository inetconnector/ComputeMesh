"""Verify binding checks against the existing Windows SBOM."""
import json
from pathlib import Path

import pytest
from tools.release.check_release_sbom import validate_binding

PORTAL = Path(__file__).resolve().parents[3] / "portal"


def test_existing_windows_sbom_binding():
    bom = json.loads((PORTAL / "sbom/computemesh-desktop-win-x64.cdx.json").read_bytes())
    component = bom["metadata"]["component"]
    digest = component["hashes"][0]["content"]
    validate_binding(bom, component["version"], digest)
    with pytest.raises(ValueError, match="version"):
        validate_binding(bom, "different-release", digest)
    with pytest.raises(ValueError, match="SHA-256"):
        validate_binding(bom, component["version"], "0" * 64)
    component["properties"].append({"name": "audit:status", "value": "review-only-candidate"})
    with pytest.raises(ValueError, match="review candidate"):
        validate_binding(bom, component["version"], digest)
