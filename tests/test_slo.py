import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from slo_report import report


class SLO(unittest.TestCase):
    def events(self):
        now = datetime(2026, 11, 30, tzinfo=timezone.utc)
        return now, [
            {
                "event": "http_request",
                "route": "/hits",
                "timestamp": now.isoformat(),
                "request_id": str(n),
                "status_code": 200,
                "duration_ms": 100,
            }
            for n in range(100)
        ]

    def test_http_503_counts_even_when_lambda_returned_normally(self):
        now, events = self.events()
        events[0]["status_code"] = 503
        result = report(events, now, True)
        self.assertEqual(result["availability"], 0.99)
        self.assertEqual(result["status"], "met")
        self.assertTrue(result["freeze_features"])
        events[1]["status_code"] = 500
        self.assertEqual(report(events, now, True)["status"], "breached")

    def test_small_or_incomplete_demo_is_not_slo_compliance(self):
        now, events = self.events()
        self.assertEqual(report(events, now)["status"], "insufficient_data")
        self.assertEqual(report(events[:2], now, True)["status"], "insufficient_data")
        self.assertIsNone(report([], now)["availability"])

    def test_p95_window_exclusions_and_duplicate_delivery(self):
        now, events = self.events()
        for item in events[:6]:
            item["duration_ms"] = 600
        self.assertEqual(report(events, now, True)["status"], "breached")
        events[0]["timestamp"] = (now - timedelta(days=31)).isoformat()
        events[1]["status_code"] = 404
        events.append(events[2])
        self.assertEqual(report(events, now)["requests"], 98)
        bad = dict(events[2], duration_ms=-1)
        with self.assertRaises(ValueError):
            report([bad], now)
