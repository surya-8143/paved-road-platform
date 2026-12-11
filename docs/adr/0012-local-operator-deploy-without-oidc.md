# 0012. Deploy from a local operator session instead of GitHub OIDC

- Status: Accepted
- Date: 2026-12-11 (records the route used since the 2026-11-21 bootstrap)

## Context

The original design deployed from GitHub Actions through an OIDC identity provider and a scoped federated role. The owner's personal account is a managed Free Plan project. A live read returned an explicit SCP denial of IAM identity-provider operations. The owner declined Paid Plan and advanced activation ([account decision](../AWS_ACCOUNT_DECISION.md), [0008](0008-keep-personal-free-plan.md)).

## Decision

GitHub CI builds, scans and signs artifacts only. A trusted local operator runs `scripts/Invoke-FreePlan.ps1` / `scripts/deploy_free_plan.py`. Credentials come from temporary `aws login` sessions passed through a refreshing credential process. The runner checks account, Free Plan status, credits, the signed release, the saved-plan digest, the package hash and fresh regional inventory before it applies ([Free Plan runbook](../AWS_BOOTSTRAP.md)). `bootstrap/` keeps `enable_github_oidc=false`.

## Consequences

- No long-lived AWS keys are stored in GitHub.
- This is not unattended continuous deployment. The operator's owner session is broad. The local checks prevent mistakes and do not form an IAM boundary against the owner ([threat model](../THREAT_MODEL.md)).
- The OIDC deployment roles remain in code with mock tests and token inspection only. AWS federation is not demonstrated. A compatible account would allow the missing role-assumption tests.
