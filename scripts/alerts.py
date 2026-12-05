"""Owner-requested alerts; sensitive email and Terraform state stay outside Git."""

import json
from pathlib import Path


def validate_alert_plan(plan, account, region):
    expected = {
        "aws_sns_topic.alerts",
        "aws_sns_topic_subscription.email",
        "aws_budgets_budget.monthly",
    }
    if (
        plan.get("errored")
        or plan["variables"]["account_id"]["value"] != account
        or plan["variables"]["region"]["value"] != region
    ):
        raise ValueError("Invalid notification plan target")
    changes = {
        r["address"]: r for r in plan["resource_changes"] if r["mode"] == "managed"
    }
    if set(changes) != expected or any(
        r["change"]["actions"] not in (["create"], ["update"], ["no-op"])
        for r in changes.values()
    ):
        raise ValueError(
            "Only the three reviewed notification resources may be created or updated"
        )
    topic = changes["aws_sns_topic.alerts"]["change"]["after"]
    sub = changes["aws_sns_topic_subscription.email"]["change"]["after"]
    budget = changes["aws_budgets_budget.monthly"]["change"]["after"]
    email = plan["variables"]["alert_email"]["value"]
    if (
        topic["name"] != "paved-road-alerts"
        or sub["protocol"] != "email"
        or sub["endpoint"] != email
    ):
        raise ValueError("Unexpected topic or recipient")
    if (
        budget["name"] != "paved-road-monthly"
        or float(budget["limit_amount"]) != 1
        or budget["limit_unit"] != "USD"
        or budget["time_unit"] != "MONTHLY"
        or budget["budget_type"] != "COST"
    ):
        raise ValueError("Unexpected budget")
    notifications = budget["notification"]
    if (
        {n["threshold"] for n in notifications} != {80, 100}
        or len(notifications) != 2
        or any(
            n["subscriber_email_addresses"] != [email]
            or n["notification_type"] != "ACTUAL"
            for n in notifications
        )
    ):
        raise ValueError("Unexpected budget recipients or thresholds")


def status(session, account, region):
    topic = f"arn:aws:sns:{region}:{account}:paved-road-alerts"
    sns = session.client("sns")
    attrs = sns.get_topic_attributes(TopicArn=topic)["Attributes"]
    subs = [
        s
        for page in sns.get_paginator("list_subscriptions_by_topic").paginate(
            TopicArn=topic
        )
        for s in page["Subscriptions"]
    ]
    budget = session.client("budgets", region_name="us-east-1").describe_budget(
        AccountId=account, BudgetName="paved-road-monthly"
    )["Budget"]
    return {
        "topic_arn": topic,
        "confirmed_email_subscriptions": sum(
            s["Protocol"] == "email" and s["SubscriptionArn"].startswith("arn:")
            for s in subs
        ),
        "pending_subscriptions": int(attrs["SubscriptionsPending"]),
        "budget_name": budget["BudgetName"],
        "budget_limit": budget["BudgetLimit"],
        "budget_time_unit": budget["TimeUnit"],
        "delivery_receipt_verified": False,
    }


def action(session, base, args, runner):
    source = base / "alerts"
    work = source / "config"
    work.mkdir(parents=True, exist_ok=True)
    if args.action == "alerts-status":
        result = {
            "at": runner.timestamp(),
            **status(session, args.account_id, args.region),
        }
        runner.write_json(source / "status.json", result)
        print(json.dumps(result, indent=2))
        return
    if args.action == "alerts-plan":
        email_path = (
            Path(args.alert_email_file)
            if args.alert_email_file
            else base / "alert-email.txt"
        )
        email = email_path.read_text().strip()
        if "@" not in email or any(c in email for c in "\r\n"):
            raise ValueError("Invalid owner-provided email file")
        runner.sync_config(work, runner.ROOT / "bootstrap/alerts")
        runner.write_json(
            work / "input.auto.tfvars.json",
            {
                "account_id": args.account_id,
                "region": args.region,
                "alert_email": email,
            },
        )
        runner.run(["tofu", "init", "-input=false", "-lockfile=readonly"], cwd=work)
        runner.run(["tofu", "plan", "-input=false", "-out=saved.tfplan"], cwd=work)
        plan = json.loads(
            runner.run(
                ["tofu", "show", "-json", "saved.tfplan"], cwd=work, capture=True
            )
        )
        validate_alert_plan(plan, args.account_id, args.region)
        runner.write_json(work / "saved-plan.json", plan)
        meta = {
            "created_at": runner.timestamp(),
            "account_id": args.account_id,
            "region": args.region,
            "action": "alerts-plan",
            "source_sha256": runner.source_digest(),
            "sha256": runner.sha256(work / "saved.tfplan"),
        }
        runner.write_json(work / "plan-metadata.json", meta)
        print("REVIEWED_PLAN_SHA256=" + meta["sha256"])
        return
    meta = json.loads((work / "plan-metadata.json").read_text())
    runner.validate_saved_plan(
        meta,
        work / "saved.tfplan",
        args.plan_sha256,
        args.account_id,
        args.region,
        runner.source_digest(),
    )
    if meta["action"] != "alerts-plan":
        raise ValueError("Wrong notification plan operation")
    plan = json.loads(
        runner.run(["tofu", "show", "-json", "saved.tfplan"], cwd=work, capture=True)
    )
    validate_alert_plan(plan, args.account_id, args.region)
    runner.run(["tofu", "apply", "-input=false", "saved.tfplan"], cwd=work)
    runner.write_json(
        source / "apply.json",
        {"at": runner.timestamp(), "plan_sha256": meta["sha256"], "passed": True},
    )
    print(
        "Notification infrastructure applied. Email confirmation and delivery verification are separate checks."
    )
