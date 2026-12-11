# Project acceptance record

Updated December 5, 2026 (Asia/Kolkata).

**The personal Free Plan deployment passed live acceptance.** The December release passed automatic post-apply smoke, persisted its counter, emitted structured CloudWatch events and triggered an alarm email that the recipient confirmed. A controlled drift was detected, reported and repaired. Deletion and independent inventory checks covered all six workload resources. The operator uses temporary CLI credentials because the managed account restricts IAM identity providers. [Live operations evidence](evidence/aws-operations-2026-12-05.json)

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
| Monitoring | Four throttles put the December 5 alarm into ALARM. CloudWatch recorded a successful SNS action and the recipient confirmed the alarm email. | [Alarm history and receipt](evidence/aws-operations-2026-12-05.json) |
| Live release and repair | Automatic smoke observed HTTP 403 anonymously and persisted counter values 1 and 2. The audit detected one drifted Lambda. The reviewed repair restored concurrency. The session was interrupted after apply, so a separate smoke verified values 3 and 4 against DynamoDB. The next audit was clean. | [Release and recovery](evidence/aws-operations-2026-12-05.json), [drift issue](https://github.com/surya-8143/paved-road-platform/issues/8) |
| Application SLO sample | Three eligible AWS requests, zero server failures, nearest-rank p95 2191.875 ms. The sample exceeded the 500 ms latency target and was insufficient to assess 30-day compliance. | [Log evidence](evidence/aws-operations-2026-12-05.json), [SLO definitions](SLO.md) |
| Local dashboard | Grafana queried Prometheus successfully and returned passing samples for the health and greeting probes. The alert rule loaded and its delayed-firing regression passed. | [Monitoring check](evidence/local-monitoring-2026-12-05.json), [dashboard runbook](LOCAL_MONITORING.md) |
| Container security update | A fresh template rebuild flagged seven high-severity package/advisory combinations on each architecture. Alpine BusyBox and OpenSSL patches cleared the release gate on both repositories. The Lambda SHA-256 stayed identical to the package tested in AWS. | [Build findings and verified packages](evidence/container-patch-2026-12-05.json) |
| Pipeline timings | The latest available sets included nine platform main runs (median 40 s) and seven platform PR runs (median 42 s). The JSON includes all three repositories, run IDs, sample counts and elapsed-time definitions. | [Timing snapshot](evidence/pipeline-timing-2026-12-05.json) |
| Local onboarding | Three fresh service directories reached successful HTTP smoke in 107.950, 7.558 and 7.130 seconds. Docker cache was enabled. Median 7.558 seconds. | [Measurements](evidence/local-onboarding-2026-12-04.json) |
| Operations release on Kubernetes | Argo CD reconciled the patched digest at GitOps revision `44e51ad`. A ready replica served health, greeting and consecutive counter writes. The observation window was insufficient to assess the SLO. | [Patched release](evidence/local-patched-release-2026-12-05.json), [previous release](evidence/local-operations-2026-12-04.json), [SLO](SLO.md) |
| Second service on AWS | On December 11 the registered `template` service, never deployed before, went from reviewed saved plan to passing authenticated smoke in 283.765, 297.537 and 327.616 seconds (median 297.537). A fourth untimed cycle also passed. Each cycle was destroyed by the deletion-only gate; the audit reported `not_deployed`, and a final inventory found zero functions, tables, alarms and project log groups. Reported credit stayed USD 159.999744. Scaffolding, repository creation and CI are excluded. | [Cycle evidence](evidence/aws-template-ttfd-2026-12-11.json) |
| Service cleanup | Exact deletion-only plan removed Lambda, URL, table, log group and two alarms | [Cleanup result](evidence/aws-demo-cleanup-2026-11-29.json) |
| Independent cleanup audit | Region lists zero functions, tables and alarms; no demo log group; current service state has zero resources; no current lock object | [Inventory](evidence/aws-post-cleanup-inventory-2026-11-29.json), [state audit](evidence/aws-retained-state-audit-2026-11-29.json) |
| State backup | Bootstrap state encrypted outside WSL with Windows DPAPI CurrentUser; decryption round trip matched the original bytes | `scripts/Backup-BootstrapState.ps1`; private backup under `D:\CLOUD\.local\backups` |

## Current cloud state and cost scope

After the December 5 deletion-only apply removed six resources, AWS inventory found no demo workload, including its log group. The remote service state contained zero managed resource instances and no current lock object. The private versioned S3 bucket, two bounded runtime roles, SNS topic, confirmed email subscription and monthly budget were retained for future runs. [Final inventory](evidence/aws-operations-2026-12-05.json)

The December 5 account check returned FREE/ACTIVE with USD 159.999744 credit remaining. The account-wide USD 1 monthly budget reported USD 0.00 actual spend, excluding credits, at the observation time. The Free Tier usage API returned zero rows. Those snapshots have reporting lag and cannot establish the final bill. S3 state history remains metered.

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
- The weekly workstation audit depends on the computer, the signed-in user and valid AWS and GitHub sessions. Its actual drift issue was closed after a clean audit. Repair needs a reviewed plan. See [operations](OPERATIONS.md).
- The [five-minute narrated recording](demo/paved-road-demo.mp4) combines captured local terminal checks and dated AWS evidence. The [transcript and command output](demo/terminal-session.json) are included. Cloud time-to-first-deploy was measured three times for the second registered service, not for three fresh services; the platform deliberately allows two services. A complete 30-day SLO window remains unmeasured.

The [account decision](AWS_ACCOUNT_DECISION.md), [Free Plan runbook](AWS_BOOTSTRAP.md), [architecture decisions](ARCHITECTURE_DECISIONS.md) and [threat model](THREAT_MODEL.md) explain the selected tradeoffs. The AWS Academy lab was reviewed and was not used for deployment. Measured numbers are collected with their dates and methods in [metrics](evidence/metrics.md). Task procedures are in the [runbooks](runbooks/README.md).
