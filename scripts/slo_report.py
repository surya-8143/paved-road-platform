"""Evaluate structured HTTP events; small demos never establish a 30-day SLO."""

import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROUTES = {"/hello/{name}", "/hits"}


def report(events, now=None, complete_window=False):
    now = now or datetime.now(timezone.utc)
    start = now - timedelta(days=30)
    samples = {}
    for event in events:
        if event.get("event") != "http_request" or event.get("route") not in ROUTES:
            continue
        at = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
        if at.tzinfo is None:
            raise ValueError("Request timestamps must have an explicit timezone")
        if not start <= at <= now:
            continue
        status, duration = event["status_code"], event["duration_ms"]
        if not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError("Invalid HTTP status")
        if (
            not isinstance(duration, (int, float))
            or not math.isfinite(duration)
            or duration < 0
        ):
            raise ValueError("Invalid request duration")
        if 400 <= status < 500:
            continue
        identity = event["request_id"]
        if identity in samples and samples[identity] != event:
            raise ValueError("Conflicting request IDs")
        samples[identity] = event
    values = list(samples.values())
    failures = sum(e["status_code"] >= 500 for e in values)
    last_week_failures = sum(
        e["status_code"] >= 500
        and datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
        >= now - timedelta(days=7)
        for e in values
    )
    n = len(values)
    durations = sorted(e["duration_ms"] for e in values)
    availability = (n - failures) / n if n else None
    p95 = durations[math.ceil(0.95 * n) - 1] if n else None
    sufficient = complete_window and n >= 100
    met = availability is not None and availability >= 0.99 and p95 <= 500
    return {
        "window_days": 30,
        "window_end": now.isoformat(),
        "complete_window_asserted": complete_window,
        "requests": n,
        "server_failures": failures,
        "availability": availability,
        "p95_duration_ms": p95,
        "error_budget_requests": 0.01 * n,
        "error_budget_remaining_requests": 0.01 * n - failures,
        "last_week_failures": last_week_failures,
        "freeze_features": bool(n and last_week_failures > 0.005 * n),
        "status": ("met" if met else "breached") if sufficient else "insufficient_data",
    }


def read_events(path):
    events = []
    ignored = 0
    for line in path.read_text().splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            ignored += 1
            continue
        if isinstance(item, dict) and "message" in item and "event" not in item:
            try:
                item = json.loads(item["message"])
            except (json.JSONDecodeError, TypeError):
                ignored += 1
                continue
        if isinstance(item, dict):
            events.append(item)
    return events, ignored


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path)
    parser.add_argument(
        "--complete-window",
        action="store_true",
        help="Operator assertion: export covers the complete rolling 30 days",
    )
    args = parser.parse_args()
    events, ignored = read_events(args.events)
    result = report(events, complete_window=args.complete_window)
    result["non_json_lines_ignored"] = ignored
    print(json.dumps(result, indent=2))
