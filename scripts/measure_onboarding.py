"""Three real local build/run trials, explicitly separate from GitHub/AWS onboarding."""

import argparse
import json
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from new_service import scaffold


def measure(template, output):
    trials = []
    root = Path(__file__).resolve().parents[1]
    before = set(subprocess.check_output(["docker", "ps", "-q"], text=True).split())
    for number in range(1, 4):
        with tempfile.TemporaryDirectory(prefix="paved-onboarding-") as temp:
            directory = Path(temp) / "service"
            image = f"paved-road-onboarding:trial-{number}"
            start = time.monotonic()
            scaffold(template, directory, f"paved-trial-{number}", "surya-8143")
            log = output.parent / f"onboarding-trial-{number}.log"
            with log.open("w") as stream:
                subprocess.run(
                    ["docker", "build", "-t", image, str(directory)],
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
                subprocess.run(
                    ["bash", str(directory / "scripts/smoke_container.sh"), image],
                    cwd=directory,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
            trials.append(
                {
                    "trial": number,
                    "seconds_to_verified_local_run": round(time.monotonic() - start, 3),
                    "passed": True,
                }
            )
    after = set(subprocess.check_output(["docker", "ps", "-q"], text=True).split())
    if before != after:
        raise RuntimeError("Running container inventory changed unexpectedly")
    result = {
        "at": datetime.now(timezone.utc).isoformat(),
        "scope": "local scaffold + Docker build + HTTP smoke; not GitHub CI or AWS onboarding",
        "cache": "existing Docker layer/package cache allowed; three fresh source directories",
        "trials": trials,
        "median_seconds": statistics.median(
            t["seconds_to_verified_local_run"] for t in trials
        ),
        "existing_running_containers_preserved": True,
        "template_commit": subprocess.check_output(
            ["git", "-C", str(template), "rev-parse", "HEAD"], text=True
        ).strip(),
        "passed": True,
    }
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--template", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    measure(args.template.resolve(), args.output.resolve())
