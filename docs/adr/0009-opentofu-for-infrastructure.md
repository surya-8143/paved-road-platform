# 0009. Use OpenTofu for infrastructure as code

- Status: Accepted
- Date: 2026-12-11 (records a choice implemented since 2026-11-19)

## Context

The project needs saved, reviewable plans that a policy can check before anything is applied. It also needs mocked-provider unit tests that run without AWS credentials, and remote state with locking for service stacks. The implementation plan that first chose the tool is not stored in this repository. This record describes the choice as it was implemented.

## Decision

All infrastructure uses OpenTofu 1.13.9 with AWS provider 6.73.0 ([version record](../VERSIONS.md)). Versions and provider hashes are pinned in `tools/linux-*.json` and in each root's `.terraform.lock.hcl`, and `init` runs with `-lockfile=readonly`.

- `tofu test` with `mock_provider` covers the service module and the bootstrap (`modules/serverless-service/tests`, `bootstrap/tests`).
- `tofu show -json` of a saved plan is the input to the Conftest/Rego gate (`scripts/check_plan.py`, `policy/plan.rego`).
- Service stacks use the S3 backend with native S3 locking ([Free Plan runbook](../AWS_BOOTSTRAP.md)).
- Managed workload resources carry `ManagedBy = "opentofu"`. The policy rejects workload resources without that tag.

## Consequences

- Configuration keeps the `.tf` format and `terraform {}` blocks, and the AWS provider is the same `hashicorp/aws` release. The state key is still named `terraform.tfstate`.
- The pinned binary comes from the project's own installer (`scripts/install_tools.py`), not from a system package manager. Upgrades are deliberate pin changes.
- Testing with HashiCorp Terraform is not claimed. The policy's ownership tag would also reject resources tagged by another tool.
