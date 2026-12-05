"""Capture reproducible terminal chapters for the portfolio walkthrough (Ubuntu/WSL)."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def capture(root, destination, service_python):
    environment = dict(os.environ, NO_COLOR="1", TERM="dumb", PYTHONUNBUFFERED="1")
    stages = [
        (
            "What a developer inherits",
            "../paved-road-demo-service",
            "git show HEAD:.github/workflows/ci.yml | tail -n 8",
            "The generated service calls the same release workflow as the template. The full revision makes a platform update an explicit change that a reviewer can inspect. On a pull request the pipeline runs tests and checks the build. A merge to main allows separate jobs to publish the artifacts that passed. The platform, template and generated consumer are three public repositories. Start with the consumer when tracing a change from application code to a release.",
        ),
        (
            "Exercise the application",
            "../paved-road-template",
            '"$DEMO_PYTHON" -m pytest -q --disable-warnings tests/test_integration.py tests/test_observability.py',
            "These checks run during the recording. The integration test sends a Lambda Function URL event through Mangum into FastAPI. Two writes persist in an emulated DynamoDB table. Deleting the table then exercises the failure response. The logging test sends a request containing a private name, query and header and checks that none enters the event. The application records the route template, duration, status and a generated request identifier. That lets an operator investigate errors without collecting these inputs.",
        ),
        (
            "Review the artifact",
            ".",
            "jq '{commit,lambda_sha256,architectures:[.architectures[].architecture]}' ../.local/releases/observed-demo/release.json",
            "This is the downloaded release manifest. The ZIP and the container have different dependency trees, so the workflow scans them separately. Both container architectures are built on native runners. The publication job receives the image bytes that passed scanning. The signed manifest binds the ZIP digest to the source commit. The verifier checks the signing identity, software bills of materials and the two children of the signed image index before an operator can apply a cloud plan.",
        ),
        (
            "Reject a costly change",
            ".",
            "python3 -m unittest discover -s tests -p test_plan_policy.py -v 2>&1 | sed -n '/test_unapproved_resource_type/p; /test_oversized_lambda/p; /test_unknown_limits/p; /Ran /p; /^OK$/p'",
            "The policy evaluates the planned infrastructure, including resources already present and the temporary peak when one resource replaces another. These regression tests present a network gateway, excess function memory and unknown values to the evaluator. An expected rejection passes the corresponding test. Before a real deployment the runner also reads regional inventory, checks the package hash again and applies the reviewed binary plan. That second check catches changes between review and deployment.",
        ),
        (
            "Observe GitOps reconciliation",
            ".",
            'kubectl --kubeconfig "$HOME/.kube/paved-road.yaml" --context kind-paved-road -n argocd get application paved-road-demo -o custom-columns=APP:.metadata.name,SYNC:.status.sync.status,HEALTH:.status.health.status && jq \'[.checks[]|select(.case=="argocd-self-heal")|{case,seconds,restored_replicas}]\' docs/evidence/recovery-recreated-2026-11-20.json',
            "The first line queries the local cluster during recording. The second reads a saved recovery drill. Argo CD reconciled a manual replica change back to the declared value. Admission checks separately exercised a signed image, an unsigned image and an image signed by the wrong workflow. A real outage revealed that scaling the admission controller to zero removed its webhooks. A Kubernetes admission policy now guards that operation. This is a single-node cluster sized for the development laptop.",
        ),
        (
            "Verify the AWS request path",
            ".",
            "jq '{at,unauthenticated_status,counter_values,dynamodb_consistent_read,url_authentication}' docs/evidence/aws-demo-smoke-2026-11-29.json",
            "Here the terminal reads a dated AWS smoke result. An anonymous request received a forbidden response. A signed caller reached the same service and incremented the counter twice. A strongly consistent database read returned the second value. The runtime role can update its own counter key. The operator deploys using temporary credentials because the managed personal account restricts creation of an identity provider. Live federation from GitHub would require an account that permits that setup.",
        ),
        (
            "Inspect operations and cleanup",
            ".",
            "jq '{confirmed_email_subscriptions,pending_subscriptions,budget_limit}' docs/evidence/aws-alerts-2026-11-30.json && jq '{resources_destroyed,bootstrap_retained}' docs/evidence/aws-demo-cleanup-2026-11-29.json",
            "These two files describe different events and are labelled by date. AWS confirmed an email subscription and a one dollar monthly budget. The earlier service teardown removed six workload resources, including the table and logs. The private state bucket and bounded runtime roles were retained for another run. For operations, the project checks usage and drift through a local audit. The SLO report counts HTTP failures. A short demonstration produces insufficient data for a thirty day reliability claim.",
        ),
        (
            "Measure onboarding",
            ".",
            "jq '{seconds:[.trials[].seconds_to_verified_local_run],median_seconds,existing_running_containers_preserved}' docs/evidence/local-onboarding-2026-12-04.json",
            "Each trial created a new service folder, built a container and exercised the HTTP endpoints. The first build took longer to obtain its dependencies. The next two reused the Docker cache. The benchmark ends at the first successful local smoke test. A new cloud service also needs repository registration, bounded permissions and a verified release. The project acceptance record links the underlying evidence so a reviewer can reproduce a particular check and see exactly what was measured.",
        ),
    ]
    environment["DEMO_PYTHON"] = str(service_python)
    chapters = []
    for title, directory, command, narration in stages:
        started = time.monotonic()
        proc = subprocess.Popen(
            ["bash", "-o", "pipefail", "-c", command],
            cwd=root / directory,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        events = []
        for line in proc.stdout:
            events.append(
                [
                    round(time.monotonic() - started, 3),
                    re.sub(r"\x1b\[[0-9;]*m", "", line.rstrip()),
                ]
            )
        if proc.wait():
            raise RuntimeError(f"{title} failed: {events[-3:]}")
        chapters.append(
            dict(
                title=title,
                command=command,
                directory=directory,
                narration=narration,
                output=events,
            )
        )
    destination.write_text(
        json.dumps(
            {
                "captured_utc": datetime.now(timezone.utc).isoformat(),
                "chapters": chapters,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--service-python", type=Path, default=Path(sys.executable))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture(Path(__file__).resolve().parents[1], args.output, args.service_python)
