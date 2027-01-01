"""Calculate Article 14 reporting deadlines locally. Does not submit reports."""
from __future__ import annotations

import argparse
import calendar
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path


def timestamp(value: str) -> datetime:
    result = datetime.fromisoformat(value)
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("Timestamps must include a timezone")
    return result.astimezone(UTC)


def next_month(value: datetime) -> datetime:
    year, month = (value.year + 1, 1) if value.month == 12 else (value.year, value.month + 1)
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


def calculate(event: dict, as_of: datetime) -> dict:
    kind = event["kind"]
    if kind not in {"actively_exploited_vulnerability", "severe_incident"}:
        raise ValueError("Unsupported event kind")
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as_of must include a timezone")
    as_of = as_of.astimezone(UTC)
    aware = timestamp(event["aware_at"])
    if aware > as_of:
        raise ValueError("Awareness cannot be in the future")

    def recorded(field: str) -> datetime | None:
        value = event.get(field)
        if not value:
            return None
        instant = timestamp(value)
        if instant > as_of:
            raise ValueError(f"{field} cannot be in the future")
        return instant

    early = recorded("early_warning_at")
    notification = recorded("notification_at")
    final = recorded("final_report_at")
    correction = recorded("corrective_or_mitigating_measure_at")
    if any(value and value < aware for value in (early, notification, final)):
        raise ValueError("Report timestamps cannot precede awareness")
    if early and notification and early > notification:
        raise ValueError("Early warning cannot follow notification")
    if notification and final and final < notification:
        raise ValueError("Final report cannot precede notification")
    trigger = correction if kind == "actively_exploited_vulnerability" else notification
    final_due = (trigger + timedelta(days=14) if kind == "actively_exploited_vulnerability"
                 else next_month(trigger)) if trigger else None

    def milestone(due: datetime | None, completed: datetime | None) -> dict:
        if completed and due:
            status = "recorded_on_time" if completed <= due else "recorded_late"
        elif due:
            status = "overdue" if as_of > due else "pending"
        else:
            status = "trigger_not_recorded"
        return {"due_at": due.isoformat() if due else None,
                "recorded_at": completed.isoformat() if completed else None, "status": status}

    return {"kind": kind, "as_of": as_of.isoformat(),
            "exercise": event.get("exercise") is True,
            "early_warning": milestone(aware + timedelta(hours=24), early),
            "notification": milestone(aware + timedelta(hours=72), notification),
            "final_report": milestone(final_due, final),
            "scope": "Deadline aid only. Verify classification, report contents and actual submission separately."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", type=Path, help="Local event JSON file")
    parser.add_argument("--as-of", help="Timezone-aware evaluation time, defaults to now")
    args = parser.parse_args()
    try:
        event = json.loads(args.event.read_text(encoding="utf-8"))
        result = calculate(event, timestamp(args.as_of) if args.as_of else datetime.now(UTC))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
