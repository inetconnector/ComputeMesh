"""Prevent unsupported CRA support and exemption claims in portal text."""
import json
import re
from pathlib import Path

PORTAL = Path(__file__).resolve().parents[3] / "portal"


def test_cra_support_translations_match_static_german():
    source = (PORTAL / "portal-core.js").read_text(encoding="utf-8")
    for key, pages in (
        ("dl_cra_desc", ("downloads.html", "downloads/index.html")),
        ("terms_cra_p1", ("terms.html",)),
    ):
        matches = re.findall(rf"(?m)^\s*{key}: (.+),\s*$", source)
        assert len(matches) == 2
        english, german = map(json.loads, matches)
        assert "assessed" in english and "geprüft" in german
        for value in (english, german):
            assert not any(claim in value.lower() for claim in (
                "12 months", "12 monate", "2027-12", "non-commercial", "nicht-kommerziell",
            ))
        for page in pages:
            html = (PORTAL / page).read_text(encoding="utf-8")
            assert f'<p data-i18n="{key}">{german}</p>' in html


def test_cra_description_avoids_unverified_support_end():
    html = (PORTAL / "cra/index.html").read_text(encoding="utf-8")
    description = re.search(r'<meta name="description" content="([^"]+)"', html)
    assert description and "2027-12" not in description.group(1)
