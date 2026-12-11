# Runbook: review a Dependabot bump

Dependabot is configured in all three repositories. It runs weekly for GitHub Actions, and for the Docker base image in the template and demo. Each ecosystem has at most three open PRs. Major and minor Python base-image updates are ignored. Python packages are hash-locked in `requirements*.txt` and updated by hand.

1. Check the diff. Actions must stay pinned to a full 40-character commit SHA, with the version in a trailing comment. Base images must stay digest-pinned.
2. Read the upstream release notes for the old-to-new range. Look for permission changes, Node runtime changes and new network calls.
3. Make sure the PR's own CI passed: `Platform checks`, or the service `ci.yml` calling `build-scan-sign.yml`. A pull request has read-only permissions and never publishes.
4. For a base-image bump, confirm that the Trivy gate passed on both architectures without new ignore rules. Compare with [container-patch-2026-12-05.json](../evidence/container-patch-2026-12-05.json).
5. Run locally in WSL: `actionlint` and `python3 -m unittest discover -s tests -v` (platform), or `make test` (services).
6. For a platform workflow bump, merge it first. Then follow [release a platform version](release-a-platform-version.md) so that consumers pick up the new SHA deliberately.
7. If the bump breaks a gate, close it with a note instead of weakening the gate.
