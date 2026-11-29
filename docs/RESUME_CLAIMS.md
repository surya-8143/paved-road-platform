# Resume claims supported by this project

Suggested title: **Paved Road — Secure Service Delivery Platform**.

Suggested bullets (choose the strongest three that fit your resume):

- Built a reusable three-repository service delivery platform with GitHub Actions, deterministic Lambda packaging, native AMD64/ARM64 containers, Trivy security gates, Cosign signatures and CycloneDX SBOM attestations.
- Deployed a signed Python service to AWS Lambda and DynamoDB using OpenTofu, scoped runtime IAM boundaries, private versioned S3 state and fresh-inventory policy checks; verified authenticated HTTP access, persistent writes, drift repair and teardown.
- Implemented Argo CD GitOps and Kyverno admission controls; passed 15 admission cases and seven recovery checks, including unsigned-image rejection, unsafe-container rejection and a real webhook-outage drill.
- Recreated the local cluster from a clean checkout in 690.591 seconds to readiness, then reran the admission/recovery checks while preserving unrelated Docker containers.

The platform currently has 41 unit/regression tests; the service has 20 tests and previously measured 100% coverage of its current application code. Keep these counts tied to the referenced version. Do not imply coverage of the entire platform from the application coverage measurement.

The generated consumer's first successful hosted CI run took 221 seconds from run creation to completion. This is pipeline runtime, not total developer onboarding time. The cluster's 690.591-second number is time to ready, not total duration including subsequent drills.

## Explain the tradeoffs honestly

The AWS account remains on the personal Free Plan. Its managed restrictions block IAM identity-provider operations, so this profile deploys through a local temporary-credential session; it does **not** implement unattended GitHub-to-AWS OIDC CD. The deployment operator's owner role is broad, while the application runtime role is bounded. AWS drift repair is operator-driven; Argo CD self-healing is automated locally.

Do not claim production readiness, high availability, a zero-spend guarantee, SLSA certification, or enforced Kubernetes NetworkPolicy. The local cluster is single-node, the default CNI does not enforce NetworkPolicy, and CloudWatch alarms have no email/SNS notification target. Recorded credit balances are not a final billing statement.

A good interview explanation should cover the policy bug found during live refresh, the admission shutdown gap found during recovery testing, why non-idempotent DynamoDB increments disable automatic retries, and how the signed artifact is tied to the exact saved plan. These are stronger evidence of engineering judgment than a list of tool names.
