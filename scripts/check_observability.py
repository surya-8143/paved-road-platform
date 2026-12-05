"""Verify the local Grafana dashboard and both live Prometheus probe series."""

import argparse
import json
import re
import select
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


@contextmanager
def forward(kubectl, service, port):
    process = subprocess.Popen(
        [
            *kubectl,
            "port-forward",
            "--address=127.0.0.1",
            "service/" + service,
            f":{port}",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        if not select.select([process.stdout], [], [], 20)[0]:
            raise RuntimeError(f"Timed out opening the {service} tunnel")
        line = process.stdout.readline()
        match = re.search(r"Forwarding from 127\.0\.0\.1:(\d+)", line)
        if not match:
            raise RuntimeError(f"Could not forward {service}: {line.strip()}")
        yield "http://127.0.0.1:" + match[1]
    finally:
        process.terminate()
        process.wait(timeout=10)


def get(url):
    with urlopen(url, timeout=8) as response:
        return json.load(response)


def verify(kubeconfig):
    kubectl = [
        "kubectl",
        "--kubeconfig",
        str(kubeconfig),
        "--context",
        "kind-paved-road",
        "--namespace",
        "paved-road-observability",
    ]
    for name in ["prometheus", "grafana"]:
        subprocess.run(
            [*kubectl, "rollout", "status", "deployment/" + name, "--timeout=240s"],
            check=True,
        )
    with (
        forward(kubectl, "prometheus", 9090) as prometheus,
        forward(kubectl, "grafana", 3000) as grafana,
    ):
        health = get(grafana + "/api/health")
        dashboard = get(grafana + "/api/dashboards/uid/paved-service")["dashboard"]
        if health.get("database") != "ok" or dashboard.get("uid") != "paved-service":
            raise RuntimeError("Grafana did not load the project dashboard")
        panels = [p["title"] for p in dashboard["panels"]]
        if len(panels) != 4:
            raise RuntimeError("Expected four provisioned HTTP probe panels")
        query = urlencode({"query": 'probe_success{job="paved-demo-probe"}'})
        proxy = grafana + "/api/datasources/proxy/uid/paved-prom/api/v1/query?"
        for _ in range(12):
            data = get(proxy + query)
            successes = {
                row["metric"]["endpoint"]: float(row["value"][1])
                for row in data["data"]["result"]
            }
            if successes == {"greeting": 1, "health": 1}:
                break
            time.sleep(3)
        else:
            raise RuntimeError(
                f"Expected both HTTP probes to pass, received {successes}"
            )
        rules = get(prometheus + "/api/v1/rules")["data"]["groups"]
        rule = next(
            rule
            for group in rules
            for rule in group["rules"]
            if rule["name"] == "PavedDemoProbeUnavailable"
        )
        if rule["health"] != "ok":
            raise RuntimeError("The availability alert rule is unhealthy")
        return {
            "at": datetime.now(timezone.utc).isoformat(),
            "cluster": "kind-paved-road",
            "grafana_version": health["version"],
            "dashboard_uid": dashboard["uid"],
            "panels": panels,
            "probe_success_via_grafana": successes,
            "rule": {
                "name": rule["name"],
                "health": rule["health"],
                "state": rule["state"],
            },
            "scope": "in-cluster synthetic HTTP probes of the local demo",
            "passed": True,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--kubeconfig", type=Path, default=Path.home() / ".kube/paved-road.yaml"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = json.dumps(verify(args.kubeconfig), indent=2)
    if args.output:
        args.output.write_text(output + "\n")
    print(output)
