import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from cloud_audit import remaining_workload, usage, usage_summary


class UsageGuard(unittest.TestCase):
    def test_threshold_zero_allowances_and_nonfinite_values(self):
        rows = [
            {"limit": 100, "actualUsageAmount": 80},
            {"limit": 100, "actualUsageAmount": 81, "service": "example"},
            {"limit": 0, "actualUsageAmount": 5},
        ]
        result = usage_summary(rows)
        self.assertEqual(result["rows_checked"], 3)
        self.assertEqual(len(result["above_80_percent"]), 2)
        with self.assertRaises(ValueError):
            usage_summary([{"limit": 100, "actualUsageAmount": float("nan")}])

    def test_all_pages_are_checked_and_denied_or_unknown_reads_fail(self):
        session = Mock()
        client = session.client.return_value
        client.get_free_tier_usage.side_effect = [
            {"freeTierUsages": [], "nextToken": "page2"},
            {"freeTierUsages": [{"limit": 10, "actualUsageAmount": 9}]},
        ]
        self.assertEqual(len(usage(session)["above_80_percent"]), 1)
        client.get_free_tier_usage.side_effect = [{}]
        with self.assertRaises(ValueError):
            usage(session)
        client.get_free_tier_usage.side_effect = RuntimeError("denied")
        with self.assertRaises(RuntimeError):
            usage(session)

    def test_partial_records_fail(self):
        for row in [{"limit": 10}, {"actualUsageAmount": 7}]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                usage_summary([row])

    def test_teardown_checks_exact_log_group_across_pages(self):
        names = {"lambda": "Functions", "dynamodb": "TableNames", "logs": "logGroups"}
        clients = {name: Mock() for name in [*names, "cloudwatch"]}
        for name, key in names.items():
            clients[name].get_paginator.return_value.paginate.return_value = [{key: []}]
        clients["cloudwatch"].describe_alarms.return_value = {"MetricAlarms": []}
        clients["logs"].get_paginator.return_value.paginate.return_value = [
            {"logGroups": [{"logGroupName": "/aws/lambda/paved-demo-other"}]},
            {"logGroups": [{"logGroupName": "/aws/lambda/paved-demo"}]},
        ]
        session = Mock()
        session.client.side_effect = clients.__getitem__
        self.assertEqual(remaining_workload(session, "paved-demo"), ["log_group"])
