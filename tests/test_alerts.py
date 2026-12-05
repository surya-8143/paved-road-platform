import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from alerts import validate_alert_plan


class Alerts(unittest.TestCase):
    def plan(self):
        values = {
            "aws_sns_topic.alerts": {"name": "paved-road-alerts"},
            "aws_sns_topic_subscription.email": {
                "protocol": "email",
                "endpoint": "test@example.com",
            },
            "aws_budgets_budget.monthly": {
                "name": "paved-road-monthly",
                "budget_type": "COST",
                "limit_amount": "1.0",
                "limit_unit": "USD",
                "time_unit": "MONTHLY",
                "notification": [
                    {
                        "threshold": n,
                        "notification_type": "ACTUAL",
                        "subscriber_email_addresses": ["test@example.com"],
                    }
                    for n in [80, 100]
                ],
            },
        }
        return {
            "variables": {
                k: {"value": v}
                for k, v in {
                    "account_id": "123456789012",
                    "region": "ap-southeast-2",
                    "alert_email": "test@example.com",
                }.items()
            },
            "resource_changes": [
                {
                    "address": a,
                    "mode": "managed",
                    "change": {"actions": ["create"], "after": v},
                }
                for a, v in values.items()
            ],
        }

    def test_exact_topic_recipient_and_one_dollar_budget(self):
        validate_alert_plan(self.plan(), "123456789012", "ap-southeast-2")

    def test_rejects_sms_changed_recipient_budget_and_foreign_resource(self):
        for index, key, value in [
            (1, "protocol", "sms"),
            (1, "endpoint", "other@example.com"),
            (2, "limit_amount", "100"),
        ]:
            plan = self.plan()
            plan["resource_changes"][index]["change"]["after"][key] = value
            with self.assertRaises(ValueError):
                validate_alert_plan(plan, "123456789012", "ap-southeast-2")
        plan = self.plan()
        plan["resource_changes"].append(copy.deepcopy(plan["resource_changes"][0]))
        plan["resource_changes"][-1]["address"] = "aws_sns_topic.foreign"
        with self.assertRaises(ValueError):
            validate_alert_plan(plan, "123456789012", "ap-southeast-2")
