# Measured metrics

Collected 2026-12-11 from the [acceptance record](../PROJECT_STATUS.md) and the dated JSON files in this folder. Each number keeps its original date and method. Nothing below was re-measured in AWS. Rows marked "local, 2026-12-11" were re-run on the development laptop (Ubuntu 24.04 on WSL2) for this page.

## Delivery speed

| Metric | Value | Date | How measured | Source |
| --- | --- | --- | --- | --- |
| Platform CI, main pushes | median 40 s (n=9) | 2026-12-05 | GitHub `updated_at - created_at` over the latest ten completed runs, failures included, queue time included | [pipeline-timing](pipeline-timing-2026-12-05.json) |
| Platform CI, pull requests | median 42 s (n=7) | 2026-12-05 | same | same |
| Template CI, main pushes | median 192.5 s (n=10) | 2026-12-05 | same | same |
| Template CI, pull requests | median 66.5 s (n=2) | 2026-12-05 | same | same |
| Demo service CI, main pushes | median 218.5 s (n=6) | 2026-12-05 | same; no demo PR runs in the sample | same |
| First CI run of a generated repository | 221 s | 2026-11-20 | single GitHub run, CI duration only | [SUPPLY_CHAIN_EVIDENCE.md](../SUPPLY_CHAIN_EVIDENCE.md) |
| Local onboarding (scaffold, Docker build, HTTP smoke) | 107.950 / 7.558 / 7.130 s, median 7.558 s | 2026-12-04 | `scripts/measure_onboarding.py`, three fresh directories, warm Docker cache allowed | [local-onboarding](local-onboarding-2026-12-04.json) |
| Cloud time to first deploy, `template` service (reviewed saved plan to first passing authenticated smoke) | 283.765 / 297.537 / 327.616 s, median 297.537 s | 2026-12-11 | `Invoke-FreePlan.ps1` plan, review, apply with automatic smoke; excludes scaffolding, repo creation and CI; each cycle torn down | [aws-template-ttfd](aws-template-ttfd-2026-12-11.json) |
| Clean kind cluster recreation to ready | 690.591 s | 2026-11-20 | `scripts/test_recreate_cluster.py` from a clean checkout; 21 other containers preserved | [recreation](recreation-2026-11-20.json) |

## Gates and tests

| Metric | Value | Date | How measured | Source |
| --- | --- | --- | --- | --- |
| Unsafe PRs rejected by hosted policy gate | 6 of 6; 8 of 8 with PRs 11-12 | 2026-12-04 / 2026-12-11 | draft PRs against the offline example, GitHub Actions | [GATE_EVIDENCE.md](../GATE_EVIDENCE.md) |
| Kubernetes admission checks | 15 accept/reject + 7 recovery checks passed | 2026-11-20 | `scripts/test_admission.py`, `scripts/test_kubernetes_recovery.py` | [admission-recreated](admission-recreated-2026-11-20.json), [recovery-recreated](recovery-recreated-2026-11-20.json) |
| IAM simulations on the runtime role | 5 (1 allow, 4 deny) as expected | 2026-11-21 | IAM policy simulator | [aws-runtime-policy](aws-runtime-policy-2026-11-21.json) |
| Application tests | 23 tests, 100% application coverage | 2026-12-05 | demo service CI | [PROJECT_STATUS.md](../PROJECT_STATUS.md) |
| Platform unit and regression tests | 54 (recorded); 60 locally, including public-URL exception and wildcard-IAM cases | 2026-12-05 / local, 2026-12-11 | `python3 -m unittest discover -s tests` | this branch |
| Mocked module tests / bootstrap plans | 3 / 6 passed | local, 2026-12-11 | `bash scripts/check_infrastructure.sh` (`tofu test`, mock provider, dummy credentials) | this branch |
| Conftest rules evaluated against the offline plan | 22 passed (18 recorded before the public-URL rules were split by cause) | local, 2026-12-11 | `python3 scripts/check_plan.py build/offline-plan.json` | this branch |

## AWS runtime (personal Free Plan, ap-southeast-2)

| Metric | Value | Date | Source |
| --- | --- | --- | --- |
| Resources created by the reviewed deploy plan | 6 | 2026-11-21 | [aws-demo-deploy](aws-demo-deploy-2026-11-21.json) |
| Anonymous request status | HTTP 403 (each smoke) | 2026-11-21, 11-29, 12-05 | [smoke](aws-demo-smoke-2026-11-29.json), [operations](aws-operations-2026-12-05.json) |
| Concurrency brake | 2 -> 0 gave `TooManyRequestsException`; one-resource repair back to 2 | 2026-11-26 | [brake](aws-concurrency-brake-2026-11-26.json), [repair](aws-drift-repair-2026-11-26.json) |
| Throttle alarm | 4 throttles -> ALARM, SNS action succeeded, email receipt confirmed | 2026-12-05 | [operations](aws-operations-2026-12-05.json) |
| Latency sample | 3 eligible requests, 0 server failures, nearest-rank p95 2191.875 ms (target 500 ms; too few requests to assess the SLO) | 2026-12-05 | [operations](aws-operations-2026-12-05.json), [SLO.md](../SLO.md) |
| Template service cycles | 4 deploys, 4 passing smokes (anonymous 403, counter 1/2 matched DynamoDB), 4 deletion-only teardowns; final inventory 0 functions, 0 tables, 0 alarms, 0 project log groups; credit unchanged at USD 159.999744 | 2026-12-11 | [aws-template-ttfd](aws-template-ttfd-2026-12-11.json) |
| Post-cleanup inventory | 0 service resources, 0 state locks | 2026-12-05 | [operations](aws-operations-2026-12-05.json) |
| Account credit / budget actual spend | USD 159.999744 credit; USD 0.00 actual spend, credits excluded (reporting lags) | 2026-12-05 | [operations](aws-operations-2026-12-05.json) |

## Code size

Counted on 2026-12-11 with `python3 scripts/count_lines.py paved-road-platform paved-road-template paved-road-demo-service`. Only Git-tracked files are counted. Blank lines and whole-line comments are excluded. Docstrings and block comments count as code. `cloc` and `tokei` were not installed, so this dependency-free counter was used instead.

| Language | Platform (`fb041a0`) | Template (`7fc3c2f`) | Demo service (`44e51ad`) |
| --- | --- | --- | --- |
| OpenTofu (`.tf`, `.tftest.hcl`) | 635 (15 files) | - | - |
| Rego | 247 (1) | - | - |
| GitHub Actions workflows | 277 (2) | 61 (2) | 115 (3) |
| Python (scripts, app, tests) | 2,875 (37) | 602 (13) | 602 (13) |
| Shell | 134 (5) | 48 (2) | 48 (2) |
| PowerShell | 123 (4) | - | - |
| Kubernetes / GitOps YAML | 457 (17) | - | 70 (3) |
