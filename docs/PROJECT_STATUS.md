# Project acceptance record

Updated December 4, 2026 (Asia/Kolkata).

**The November workload completed a live deploy, smoke test, drift repair and teardown on the personal Free Plan.** The December operations release passed GitHub CI, signature verification and a live local Kubernetes check. Its AWS deployment with automatic smoke, structured cloud logs, SNS alarm action, inbox delivery and follow-up cleanup still need a fresh signed-in run. The managed account restricts IAM identity providers, so the operator reviews and applies cloud changes locally with temporary credentials.

## Verified results

| Area | Measured result | Evidence |
| --- | --- | --- |
| Application | 23 tests and 100% application coverage, including Function URL events through Mangum into emulated DynamoDB, storage failure and structured logs | [Demo CI](https://github.com/surya-8143/paved-road-demo-service/actions/runs/46360692998) |
| Platform checks | 54 unit and regression tests, three mocked service-module tests, six mocked bootstrap plans and 18 policy checks against an OpenTofu plan | Platform CI and local check scripts |
| Hosted policy gates | Six draft PRs rejected in the infrastructure policy step. Platform main requires the GitHub Actions check for admins as well as contributors. The solo project requires zero additional reviewer approvals. | [Pull requests and failed runs](GATE_EVIDENCE.md) |
| Supply chain | Deterministic Lambda ZIP; native AMD64/ARM64 image gates; exact scanned-byte publication; signed manifests/artifacts and SBOM attestations | [Supply-chain evidence](SUPPLY_CHAIN_EVIDENCE.md) |
| Negative release gate | Real vulnerable dependencies and empty inventory reject publication | CI fixture and scanner tests |
| Reuse | Third repository generated from the GitHub template; first successful CI run elapsed 221 seconds | [Supply-chain evidence](SUPPLY_CHAIN_EVIDENCE.md) |
| GitOps and admission | Argo CD reached Synced/Healthy; 15 live acceptance/rejection checks and seven recovery checks passed | [Kubernetes runbook](KUBERNETES.md) and recreated-cluster evidence |
| Reproduction | Clean-checkout cluster recreation took 690.591 seconds to ready; all admission/recovery checks then passed; 21 other containers preserved | [Recreation evidence](evidence/recreation-2026-11-20.json) |
| AWS bootstrap | Private versioned/encrypted S3 state and two Lambda-only bounded runtime roles; 13 managed resource instances created | [Bootstrap result](evidence/aws-bootstrap-2026-11-21.json) |
| Runtime permissions | Own counter update allowed; other key, other table, deletion and IAM administration denied in five IAM simulations | [Simulation evidence](evidence/aws-runtime-policy-2026-11-21.json) |
| AWS deployment | Exact reviewed binary plan deployed six resources from the signed Lambda ZIP, with fresh regional inventory and policy checks | [Deployment result](evidence/aws-demo-deploy-2026-11-21.json) |
| Authentication and persistence | Anonymous 403; signed health/hello requests passed; counter values 1/2 on November 21 and 3/4 on November 29 matched consistent DynamoDB reads | [First smoke](evidence/aws-demo-smoke-2026-11-21.json), [post-repair smoke](evidence/aws-demo-smoke-2026-11-29.json) |
| Cloud recovery | Concurrency 2 -> 0 rejected invocation; saved plan repaired 0 -> 2 with exactly one resource update | [Brake](evidence/aws-concurrency-brake-2026-11-26.json), [repair](evidence/aws-drift-repair-2026-11-26.json) |
| Monitoring | Four throttles moved the November 26 alarm to ALARM. AWS subsequently confirmed one SNS email subscription and a USD 1 monthly budget. Service-alarm email delivery awaits a new test. | [CloudWatch](evidence/aws-throttle-monitoring-2026-11-26.json), [SNS and budget](evidence/aws-alerts-2026-11-30.json) |
| Local onboarding | Three fresh service directories reached successful HTTP smoke in 107.950, 7.558 and 7.130 seconds. Docker cache was enabled. Median 7.558 seconds. | [Measurements](evidence/local-onboarding-2026-12-04.json) |
| Operations release on Kubernetes | Argo CD reconciled the verified digest. One replica served health, greeting and consecutive counter writes. The report classified three eligible requests as insufficient SLO data. | [Local operations evidence](evidence/local-operations-2026-12-04.json), [SLO](SLO.md) |
| Service cleanup | Exact deletion-only plan removed Lambda, URL, table, log group and two alarms | [Cleanup result](evidence/aws-demo-cleanup-2026-11-29.json) |
| Independent cleanup audit | Region lists zero functions, tables and alarms; no demo log group; current service state has zero resources; no current lock object | [Inventory](evidence/aws-post-cleanup-inventory-2026-11-29.json), [state audit](evidence/aws-retained-state-audit-2026-11-29.json) |
| State backup | Bootstrap state encrypted outside WSL with Windows DPAPI CurrentUser; decryption round trip matched the original bytes | `scripts/Backup-BootstrapState.ps1`; private backup under `D:\CLOUD\.local\backups` |

## Current cloud state and cost scope

The last independent workload inventory was taken after teardown on November 29. It found zero workload resources. The private S3 state bucket, two runtime roles, their permission boundaries and state history were retained. The November 30 alert setup also retained the project SNS topic, confirmed subscription and budget. A current inventory requires a valid personal session.

The recorded November 29 account inventory reported FREE/ACTIVE and USD 139.999794 in remaining credits. A credit snapshot cannot establish the project's cost or the final bill. S3 requests, storage and state history are metered after workload teardown. The project uses the owner's existing Free Plan.

All source remains under `D:\CLOUD`; private state, plans and credential configuration are outside Git. The encrypted backup requires the same Windows user's DPAPI keys. Unrelated workspace content and Docker containers were preserved.

## Findings fixed during implementation

- Artifact scanning initially found HIGH/CRITICAL dependencies; the actual package/base was patched before release, without ignore rules or ignore-unfixed flags.
- A graceful zero-replica Kyverno shutdown removed managed webhooks. A native Kubernetes admission guard now blocks that operator mistake; a separate real outage drill verifies fail-closed behavior.
- A refreshed DynamoDB table represented AWS-owned encryption as a known empty block, which the original gate wrongly rejected. The correction accepts the exact known default representation while rejecting missing/unknown and KMS alternatives. [Observed finding](evidence/aws-refresh-policy-finding-2026-11-26.json).
- Fifteen-minute AWS credentials were insufficient for naive one-time export across longer operations. The local credential process now lets the SDK/provider refresh sessions without static GitHub keys.
- Cleanup uses a separate strict deletion-only ownership gate so low credits or unrelated capacity cannot prevent deleting this demo.

## Deliberately excluded or not demonstrated

- No automated GitHub-to-AWS OIDC deployment or live positive/negative federated STS assumptions. GitHub token claims and exact trust were inspected/tested separately; that is not AWS federation proof.
- No temporary public URL exception. The cloud endpoint remained AWS_IAM throughout the live demonstration.
- No production/high-availability claim, account-wide distributed cost lock, or hard spending cap implemented by this project. The local operator retains broad owner permissions.
- No enforced NetworkPolicy with the default kind CNI. The Kubernetes counter is process-local memory; the AWS mode uses DynamoDB.
- CloudWatch-to-SNS wiring and post-apply smoke are implemented. Actual email receipt from a service alarm is pending. The registered weekly workstation audit depends on the computer, the signed-in user and a valid AWS session. Repair needs a reviewed plan. See [operations](OPERATIONS.md).
- The [five-minute narrated recording](demo/paved-road-demo.mp4) combines captured local terminal checks and dated AWS evidence. The [transcript and command output](demo/terminal-session.json) are included. Cloud time-to-first-deploy across three fresh services and a complete 30-day SLO window remain unmeasured.

The [account decision](AWS_ACCOUNT_DECISION.md), [Free Plan runbook](AWS_BOOTSTRAP.md), [architecture decisions](ARCHITECTURE_DECISIONS.md) and [threat model](THREAT_MODEL.md) explain the selected tradeoffs. The AWS Academy lab was reviewed and was not used for deployment.
