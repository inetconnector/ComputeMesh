"""Exercise the local reporting calculations with explicit tabletop scenarios."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from tools.release.cra_reporting_deadlines import calculate, timestamp

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "docs/examples/cra-reporting"
AS_OF = timestamp("2027-03-01T00:00:00Z")


@pytest.mark.parametrize(("name", "due"), [
    ("exploited-vulnerability.json", "2027-01-23T12:00:00+00:00"),
    ("severe-incident.json", "2027-02-28T12:00:00+00:00"),
])
def test_tabletop_deadlines(name, due):
    event = json.loads((EXAMPLES / name).read_bytes())
    result = calculate(event, AS_OF)
    assert result["exercise"] is True
    assert result["final_report"]["due_at"] == due
    assert all(result[key]["status"] == "recorded_on_time"
               for key in ("early_warning", "notification", "final_report"))


def test_overdue_and_missing_trigger():
    result = calculate({"kind": "severe_incident", "aware_at": "2027-01-01T00:00:00Z"}, AS_OF)
    assert result["early_warning"]["status"] == "overdue"
    assert result["notification"]["status"] == "overdue"
    assert result["final_report"]["status"] == "trigger_not_recorded"


def test_late_notification_and_timezone():
    result = calculate({"kind": "actively_exploited_vulnerability", "aware_at": "2027-01-01T01:00:00+01:00",
                        "notification_at": "2027-01-04T00:00:01Z"}, AS_OF)
    assert result["notification"]["due_at"] == "2027-01-04T00:00:00+00:00"
    assert result["notification"]["status"] == "recorded_late"
    assert result["final_report"]["due_at"] is None


@pytest.mark.parametrize("event", [
    {"kind": "unknown", "aware_at": "2027-01-01T00:00:00Z"},
    {"kind": "severe_incident", "aware_at": "2027-01-01T00:00:00"},
    {"kind": "severe_incident", "aware_at": "2027-01-01T00:00:00Z",
     "notification_at": "2026-12-31T00:00:00Z"},
    {"kind": "severe_incident", "aware_at": "2027-01-01T00:00:00Z",
     "notification_at": "2027-04-01T00:00:00Z"},
])
def test_invalid_events_rejected(event):
    with pytest.raises(ValueError):
        calculate(event, AS_OF)


def test_cli_outputs_json():
    result = subprocess.run([sys.executable, "-m", "tools.release.cra_reporting_deadlines",
                             str(EXAMPLES / "severe-incident.json"), "--as-of", AS_OF.isoformat()],
                            cwd=ROOT, capture_output=True, text=True, check=True)
    assert json.loads(result.stdout)["final_report"]["status"] == "recorded_on_time"
