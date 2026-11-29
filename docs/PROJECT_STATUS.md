# Project acceptance record

Updated: 2026-11-29 (Asia/Kolkata).

**The selected personal Free Plan profile is implemented and live-tested.** The generated demo was deployed, exercised, repaired after controlled drift, and removed. The original GitHub-to-AWS OIDC blueprint remains unexecuted because the owner chose to keep the managed Free Plan, which denies identity-provider operations. This implementation uses a local trusted operator with automatically refreshed temporary CLI credentials.

## Verified results

| Area | Measured result | Evidence |
| --- | --- | --- |
| Application | 20 service tests; measured 100% coverage of the current app; non-root/read-only container and isolated Lambda-package smoke | Service `docs/VERIFICATION.md` and CI |
| Platform checks | 41 unit/regression tests, 3 mocked service-module tests, 6 mocked bootstrap plans, 18 policy checks on the real offline plan; format/validate/actionlint pass | Platform CI and local check scripts |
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
| Monitoring | Four throttled attempts recorded in CloudWatch; throttle alarm entered ALARM; no notification targets configured | [CloudWatch evidence](evidence/aws-throttle-monitoring-2026-11-26.json) |
| Service cleanup | Exact deletion-only plan removed Lambda, URL, table, log group and two alarms | [Cleanup result](evidence/aws-demo-cleanup-2026-11-29.json) |
| Independent cleanup audit | Region lists zero functions, tables and alarms; no demo log group; current service state has zero resources; no current lock object | [Inventory](evidence/aws-post-cleanup-inventory-2026-11-29.json), [state audit](evidence/aws-retained-state-audit-2026-11-29.json) |
| State backup | Bootstrap state encrypted outside WSL with Windows DPAPI CurrentUser; decryption round trip matched the original bytes | `scripts/Backup-BootstrapState.ps1`; private backup under `D:\CLOUD\.local\backups` |

## Current cloud state and cost scope

The demo workload is **not currently running on AWS**. Its counter data and logs were deliberately deleted during cleanup. The private S3 state bucket, two runtime roles, their permission boundaries/inline policies, and state history remain for future reproduction. At the audit there were 12 object versions, eight delete markers and 30,424 bytes in versions. Bootstrap deletion has not been executed; do not describe the account as empty.

The account API reported FREE/ACTIVE with USD 139.999794 credit remaining at the final inventory. This is a dated observation, not a final bill, cost estimate or zero-resource-cost guarantee. S3 requests/storage/history are metered even after service teardown. The owner has not approved a Paid Plan upgrade or advanced activation, and none was performed.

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
- No SNS/email alarm notifications or scheduled unattended AWS drift remediation. Cloud status checks and repair are operator-driven.
- No filmed demo is included. Use the [walkthrough](DEMO_WALKTHROUGH.md) and [resume claims](RESUME_CLAIMS.md) to present the measured results honestly.

The [account decision](AWS_ACCOUNT_DECISION.md), [Free Plan runbook](AWS_BOOTSTRAP.md), [architecture decisions](ARCHITECTURE_DECISIONS.md) and [threat model](THREAT_MODEL.md) explain the selected tradeoffs. The AWS Academy lab was reviewed and was not used for deployment.
