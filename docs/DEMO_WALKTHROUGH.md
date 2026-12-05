# Portfolio demonstration

Use the recorded evidence for historical results and the runbooks for a fresh demonstration. Do not claim that a recording or screenshot proves the present cloud state. This project uses the personal AWS **Free Plan**, with local temporary-credential deployment because GitHub-to-AWS federation is blocked in this account.

## Suggested sequence

1. Open the platform README and architecture diagram. Explain the three repositories: reusable platform, application template and generated consumer. Show that the consumer calls an immutable shared workflow revision.
2. Open the successful service CI runs and retained `v0.2.1-operations` releases linked in `SUPPLY_CHAIN_EVIDENCE.md`. Show separate Lambda and native AMD64/ARM64 gates, signed artifacts and SBOMs. Explain why rebuilding after scanning would break the evidence chain.
3. Run the platform unit suite and infrastructure checks from the README. Point to tests for unknown capacity, replacements, wrong accounts, changed packages/plans and low-credit cleanup. Show that the deliberately vulnerable fixture must fail.
4. Follow `KUBERNETES.md` for local Argo CD health, 15 admission checks and seven recovery checks. Explain the native guard added after discovering that a graceful Kyverno shutdown removes webhooks. The single-node cluster and default CNI do not provide high availability or enforced NetworkPolicy.
5. Follow `AWS_BOOTSTRAP.md` for a fresh cloud plan/apply using a signed release. Review the six resources and exact plan digest. Show an anonymous request rejected with 403, signed health/hello requests, and counter increments verified by a consistent DynamoDB read.
6. Run the controlled concurrency drift probe only on the disposable demo. Show its throttling evidence and CloudWatch alarm, inspect the repair plan's only change (`0 -> 2`), apply its exact digest and rerun the smoke check.
7. Generate and review the service destroy plan. Apply it and inspect AWS inventory afterward. Explain what remains: the protected private state bucket, old state versions and bootstrap IAM roles. Those resources are intentionally retained for reproduction; this is not an empty-account claim.

## Interview points you should be able to explain

- A signature proves identity and integrity, not vulnerability freedom or benign intent.
- A permission boundary limits granted actions; it does not grant permissions or cap spending.
- The Lambda runtime role is scoped; the local deployment operator still uses the broad managed owner session.
- `AWS_IAM` endpoints require signed requests. Public browser access is intentionally rejected.
- The online policy uses full planned resources and fresh regional inventory. A state lock is not an account-wide cost lock.
- DynamoDB uses AWS-owned encryption by default even when the provider reads an empty encryption block.
- A saved binary plan, source fingerprint and signed package hash bind review to deployment. Cleanup has its own deletion-only ownership checks.
- Kubernetes self-healing is automated through Argo CD. AWS drift repair in this Free Plan profile is operator-driven.

## Recorded walkthrough

Watch the [five-minute video](demo/paved-road-demo.mp4). Each chapter shows captured command output.
The voice reads a prepared narration. AWS release, alarm and cleanup results are dated December 5. The
[terminal session](demo/terminal-session.json) contains the commands, full output and narration.

## Claims that are not supported

Keep availability, cost and cloud identity claims within the boundaries in the [acceptance record](PROJECT_STATUS.md).
