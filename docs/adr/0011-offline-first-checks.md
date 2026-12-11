# 0011. Make every infrastructure check runnable offline first

- Status: Accepted
- Date: 2026-12-11 (records a requirement set on 2026-11-19: "Format, validate, plan offline and unit-test policies without AWS credentials")

## Context

During most of development no AWS deployment path was available: the Learner Lab could not create custom roles, and the personal account blocked identity providers ([account decision](../AWS_ACCOUNT_DECISION.md)). Every cloud action also uses up credits. CI has no AWS credentials at all.

## Decision

Each gate has an offline form that needs no AWS account:

- `examples/offline` plans the real module with deliberately fake credentials. It skips credential, metadata and account lookups and never applies.
- `scripts/check_infrastructure.sh` runs `tofu fmt`, `validate`, mocked `tofu test` for the module and the bootstrap, and an offline plan.
- `scripts/check_plan.py` evaluates that plan with the same Rego policy used online. The offline context declares zero other-stack usage.
- The `Validate infrastructure without AWS access` step in `.github/workflows/platform-checks.yml` runs those two commands on every push and pull request.

The online runner reuses the same policy. It replaces the offline context with fresh regional inventory and account checks ([0005](0005-offline-provider-unknown-source-contract.md)).

## Consequences

- Policy and module regressions are caught before any credential exists. The hosted gate rejected six unsafe draft PRs ([gate evidence](../GATE_EVIDENCE.md)).
- An offline pass is explicitly not deployment approval. One live refresh found a representation that the offline plan could not show ([refresh finding](../evidence/aws-refresh-policy-finding-2026-11-26.json)), so live acceptance evidence is still required.
