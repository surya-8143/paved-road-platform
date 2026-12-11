# Resume claims supported by this project

Suggested title: **Paved Road — Secure Service Delivery Platform**.

Suggested bullets (choose the strongest three that fit your resume):

- Built a reusable three-repository service delivery platform with GitHub Actions, deterministic Lambda packaging, native AMD64/ARM64 containers, Trivy security gates, Cosign signatures and CycloneDX SBOM attestations.
- Deployed a signed Python service to AWS Lambda and DynamoDB using OpenTofu, scoped runtime IAM boundaries, private versioned S3 state and fresh-inventory policy checks; verified authenticated HTTP access, persistent writes, drift repair and teardown.
- Implemented Argo CD GitOps and Kyverno admission controls; passed 15 admission cases and seven recovery checks, including unsigned-image rejection, unsafe-container rejection and a real webhook-outage drill.
- Deployed a second registered service to AWS in three timed cycles of reviewed plan to passing authenticated smoke test (283.765, 297.537 and 327.616 seconds, median 297.537), tearing each down with a deletion-only gate and an independent zero-resource inventory.
- Recreated the local cluster from a clean checkout in 690.591 seconds to readiness, then reran the admission/recovery checks while preserving unrelated Docker containers.

The December platform suite passed 54 tests. The service passed 23 tests and measured 100% application coverage. Six separate draft PRs failed the hosted plan policy on December 4. Two more (wildcard IAM and a four-character public-URL justification) failed on December 11. Each failure is linked from the [gate evidence](GATE_EVIDENCE.md).

The generated consumer's first successful hosted CI run took 221 seconds from run creation to completion. This is pipeline runtime, not total developer onboarding time. The 297.537-second cloud median starts at an existing signed release and registered runtime role; it excludes scaffolding, repository creation and CI. [Evidence](evidence/aws-template-ttfd-2026-12-11.json) The cluster's 690.591-second number is time to ready, not total duration including subsequent drills.

## Explain the tradeoffs honestly

The AWS account remains on the personal Free Plan. Its managed restrictions block IAM identity-provider operations, so this profile deploys through a local temporary-credential session; it does **not** implement unattended GitHub-to-AWS OIDC CD. The deployment operator's owner role is broad, while the application runtime role is bounded. AWS drift repair is operator-driven; Argo CD self-healing is automated locally.

The local cluster is single-node and uses the default kind CNI. CloudWatch recorded four throttles and a successful SNS action. The recipient confirmed the alarm email on December 5. Grafana displayed two live HTTP probes against the local service. The USD 1 budget reported USD 0.00 at the recorded check. The 30-day production SLO and final monthly spend require longer observation. [Evidence](evidence/aws-operations-2026-12-05.json)

A good interview explanation should cover the policy bug found during live refresh, the admission shutdown gap found during recovery testing, why non-idempotent DynamoDB increments disable automatic retries, and how the signed artifact is tied to the exact saved plan. These are stronger evidence of engineering judgment than a list of tool names.
