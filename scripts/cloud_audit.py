"""Read-only cloud drift and usage inspection; no apply or automatic remediation."""

import json
import math
import subprocess
from datetime import datetime


def usage_summary(rows):
    warnings = []
    for row in rows:
        if "limit" not in row or "actualUsageAmount" not in row:
            raise ValueError(
                "Free Tier usage record is missing its limit or consumption"
            )
        limit = float(row["limit"])
        actual = float(row["actualUsageAmount"])
        if (
            not math.isfinite(limit)
            or not math.isfinite(actual)
            or limit < 0
            or actual < 0
        ):
            raise ValueError("Invalid Free Tier usage values")
        if actual > limit * 0.8:
            warnings.append(
                {
                    k: row.get(k)
                    for k in [
                        "service",
                        "region",
                        "usageType",
                        "unit",
                        "limit",
                        "actualUsageAmount",
                    ]
                }
            )
    return {"rows_checked": len(rows), "above_80_percent": warnings}


def usage(session):
    client = session.client("freetier", region_name="us-east-1")
    rows = []
    tokens = set()
    token = None
    while True:
        result = client.get_free_tier_usage(**({"nextToken": token} if token else {}))
        if "freeTierUsages" not in result:
            raise ValueError("Free Tier usage is unknown, not empty")
        rows.extend(result["freeTierUsages"])
        token = result.get("nextToken")
        if not token:
            break
        if token in tokens:
            raise ValueError("Free Tier pagination repeated a token")
        tokens.add(token)
    return usage_summary(rows)


def remaining_workload(session, name):
    """List project workload names, including retained logs after Lambda deletion."""
    found = []
    for page in session.client("lambda").get_paginator("list_functions").paginate():
        if any(item["FunctionName"] == name for item in page["Functions"]):
            found.append("function")
    for page in session.client("dynamodb").get_paginator("list_tables").paginate():
        if name in page["TableNames"]:
            found.append("table")
    alarms = session.client("cloudwatch").describe_alarms(
        AlarmNames=[name + "-errors", name + "-throttles"]
    )
    found.extend(alarm["AlarmName"] for alarm in alarms["MetricAlarms"])
    group = "/aws/lambda/" + name
    pages = (
        session.client("logs")
        .get_paginator("describe_log_groups")
        .paginate(logGroupNamePrefix=group)
    )
    if any(
        item["logGroupName"] == group for page in pages for item in page["logGroups"]
    ):
        found.append("log_group")
    return sorted(found)


def action(session, base, args, runner, account_plan):
    source = base / args.service
    work = source / "deploy/service"
    report = {
        "at": runner.timestamp(),
        "account_id": args.account_id,
        "region": args.region,
        "service": args.service,
        "usage": usage(session),
        "credits": account_plan.get("accountPlanRemainingCredits"),
        "account_plan": account_plan["accountPlanType"],
        "mutated_cloud_resources": False,
    }

    def evidence_time(name):
        path = source / name
        return (
            datetime.fromisoformat(json.loads(path.read_text())["at"]).timestamp()
            if path.exists()
            else 0
        )

    if evidence_time("destroy.json") > evidence_time("apply.json"):
        present = remaining_workload(session, "paved-" + args.service)
        report["drift"] = {
            "status": "unexpected_resources_after_teardown"
            if present
            else "not_deployed",
            "changes": [],
            "remaining": present,
            "expected": "workload removed by last recorded destroy",
        }
    else:
        if not (work / ".terraform").exists():
            raise ValueError(
                "No initialized service workspace; deployment state is unknown"
            )
        # Read-only refresh/plan; a separate audit plan cannot overwrite the reviewed apply plan.
        result = subprocess.run(
            [
                "tofu",
                "plan",
                "-input=false",
                "-lock=false",
                "-detailed-exitcode",
                "-out=audit.tfplan",
            ],
            cwd=work,
            text=True,
            capture_output=True,
        )
        (work / "audit.log").write_text(result.stdout + result.stderr)
        if result.returncode not in (0, 2):
            raise RuntimeError("Drift plan failed; inspect private audit.log")
        plan = json.loads(
            runner.run(
                ["tofu", "show", "-json", "audit.tfplan"], cwd=work, capture=True
            )
        )
        changes = [
            {"address": c["address"], "actions": c["change"]["actions"]}
            for c in plan.get("resource_changes", [])
            if c["change"]["actions"] != ["no-op"]
        ]
        report["drift"] = {
            "status": "detected" if result.returncode == 2 else "clean",
            "changes": changes,
        }
    report["attention_required"] = bool(
        report["usage"]["above_80_percent"]
        or report["drift"]["status"]
        in ["detected", "unexpected_resources_after_teardown"]
    )
    source.mkdir(parents=True, exist_ok=True)
    runner.write_json(source / "audit.json", report)
    print(json.dumps(report, indent=2))
    print("AUDIT_DRIFT=" + report["drift"]["status"])
    print("AUDIT_USAGE_WARNINGS=" + str(len(report["usage"]["above_80_percent"])))
    return report
