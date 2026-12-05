"""Scaffold a new local service from the template without granting cloud access."""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

ALLOWED = {
    "app",
    "scripts",
    "tests",
    "docs",
    ".github",
    "Dockerfile",
    "Makefile",
    "LICENSE",
    "README.md",
    "pyproject.toml",
    "requirements.in",
    "requirements.txt",
    "requirements-dev.in",
    "requirements-dev.txt",
    ".gitignore",
    ".gitattributes",
    ".dockerignore",
}


def scaffold(template, destination, name, owner):
    template, destination = template.resolve(), destination.resolve()
    if not re.fullmatch(r"[a-z][a-z0-9-]{2,24}", name) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", owner
    ):
        raise ValueError("Invalid service name or GitHub owner")
    if (
        destination.exists()
        or template == destination
        or template in destination.parents
    ):
        raise ValueError("Destination must be a new directory outside the template")
    raw = subprocess.check_output(
        ["git", "-C", str(template), "ls-files", "--cached", "-z"]
    )
    files = []
    for item in raw.decode().split("\0"):
        if not item:
            continue
        relative = Path(item)
        if relative.parts[0] not in ALLOWED:
            continue
        source = template / relative
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or source.is_symlink()
            or template not in source.resolve().parents
        ):
            raise ValueError("Template contains an unsafe source path")
        if source.is_file():
            files.append((source, relative))
    if not any(path.as_posix() == "app/main.py" for _, path in files):
        raise ValueError("Template app is missing")
    destination.mkdir(parents=True, exist_ok=False)
    for source, relative in files:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (destination / "service.json").write_text(
        json.dumps(
            {
                "name": name,
                "owner": owner,
                "repository": owner + "/" + name,
                "cloud_profile": "operator-free-plan",
                "cloud_registration_required": True,
            },
            indent=2,
        )
        + "\n"
    )
    (destination / "ONBOARDING.md").write_text(
        "# " + name + "\n\nGenerated from the Paved Road template.\n\n"
        "1. Run `make lint test`, then `make smoke` in a Python 3.12 environment.\n"
        "2. Create the GitHub repository under the declared owner and push the source.\n"
        "3. Require passing Service CI before merging changes; keep the pinned platform workflow.\n"
        "4. The platform owner must review and register the repository ID, runtime role and signed release before AWS deployment.\n"
        "5. Use the platform Free Plan runbook to review a saved plan; apply runs authenticated smoke automatically.\n\n"
        "Scaffolding does not grant IAM rights, upgrade AWS, or create a public endpoint.\n"
    )
    return {
        "name": name,
        "repository": owner + "/" + name,
        "files": len(files) + 2,
        "cloud_access_granted": False,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("--owner", required=True)
    p.add_argument("--template", required=True, type=Path)
    p.add_argument("--destination", required=True, type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            scaffold(args.template, args.destination, args.name, args.owner), indent=2
        )
    )
