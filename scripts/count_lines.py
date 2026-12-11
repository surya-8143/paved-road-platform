"""Count tracked source lines by language for docs/evidence/metrics.md.

A dependency-free stand-in for cloc: only files tracked by Git are read, and
blank lines and whole-line comments are excluded. Block comments, docstrings and
trailing comments are counted as code, so results can differ slightly from cloc.
"""
import argparse
import json
import subprocess
from pathlib import Path

# category -> (path predicate, whole-line comment prefixes)
CATEGORIES = {
    "OpenTofu (.tf, .tftest.hcl)": (lambda p: p.suffix == ".tf" or p.name.endswith(".tftest.hcl"), ("#", "//")),
    "Rego": (lambda p: p.suffix == ".rego", ("#",)),
    "GitHub Actions workflows": (lambda p: p.parts[:2] == (".github", "workflows") and p.suffix in {".yml", ".yaml"}, ("#",)),
    "Python": (lambda p: p.suffix == ".py", ("#",)),
    "Shell": (lambda p: p.suffix == ".sh", ("#",)),
    "PowerShell": (lambda p: p.suffix == ".ps1", ("#",)),
    "Kubernetes/GitOps YAML": (lambda p: p.parts[0] in {"kubernetes", "gitops"} and p.suffix in {".yml", ".yaml"}, ("#",)),
}


def count(repository):
    files = subprocess.run(["git", "-C", str(repository), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0")
    result = {name: {"files": 0, "code": 0} for name in CATEGORIES}
    for name in filter(None, files):
        path = Path(name)
        for category, (matches, prefixes) in CATEGORIES.items():
            if matches(path):
                lines = (repository / path).read_text(encoding="utf-8", errors="replace").splitlines()
                code = [line for line in lines if line.strip() and not line.strip().startswith(prefixes)]
                result[category]["files"] += 1
                result[category]["code"] += len(code)
                break
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repositories", nargs="+", type=Path)
    args = parser.parse_args()
    report = {}
    for repository in args.repositories:
        commit = subprocess.run(["git", "-C", str(repository), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        report[repository.resolve().name] = {"commit": commit, "languages": count(repository)}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
