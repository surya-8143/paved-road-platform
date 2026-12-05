import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from deploy_free_plan import finish_apply


class PostDeploy(unittest.TestCase):
    def test_smoke_failure_records_infrastructure_success_but_deployment_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            with patch(
                "deploy_free_plan.smoke", side_effect=ValueError("test failure")
            ):
                with self.assertRaises(ValueError):
                    finish_apply(
                        None, "demo", "ap-southeast-2", {}, path, {"action": "apply"}
                    )
            result = json.loads((path / "apply.json").read_text())
            self.assertTrue(result["infrastructure_applied"])
            self.assertFalse(result["passed"])
            self.assertEqual(result["smoke_status"], "failed")

    def test_only_successful_smoke_marks_deployment_passed(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            with patch("deploy_free_plan.smoke") as check:
                finish_apply(
                    None, "demo", "ap-southeast-2", {}, path, {"action": "apply"}
                )
                check.assert_called_once()
            self.assertTrue(json.loads((path / "apply.json").read_text())["passed"])
