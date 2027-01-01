"""Verify streamed release integrity without contacting production."""
import hashlib
import io

import pytest
from tools.release.verify_live_downloads import verify_stream


def test_stream_accepts_exact_bytes():
    content = b"release artifact"
    verify_stream(io.BytesIO(content), len(content), hashlib.sha256(content).hexdigest())


def test_stream_rejects_truncation_corruption_and_overrun():
    content = b"release artifact"
    digest = hashlib.sha256(content).hexdigest()
    for changed in (content[:-1], content[:-1] + b"X", content + b"X"):
        with pytest.raises(ValueError):
            verify_stream(io.BytesIO(changed), len(content), digest)
