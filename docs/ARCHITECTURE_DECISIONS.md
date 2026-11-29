# Architecture decisions

Decisions updated 2026-11-21. These reflect implemented choices; live acceptance results are tracked separately in PROJECT_STATUS.md.

## 1. Separate application, platform and consumer repositories

The platform owns shared CI, release verification, policy and cluster setup. The template owns a small application and its dependency locks. A third repository generated through GitHub proves a consumer can call the pinned platform workflow. This separates reusable platform behavior from application onboarding without pretending three repositories alone create a platform.

## 2. Two independently gated runtime artifacts

Containers support local Kubernetes; a deterministic Python 3.12 ZIP supports the planned Lambda path. Container scanning cannot stand in for Lambda-package scanning: their Linux distributions, wheels and dependency inventories differ. Both artifacts have their own smoke/security gates and a signed manifest ties the release together. Native AMD64/ARM64 jobs avoid claiming an architecture was tested under a different native runtime.

## 3. Patch and pin the container base based on observed findings

Initial Debian and Alpine builds failed the actual vulnerability gate. The selected Alpine image plus a pinned Kerberos update passed without ignore files or ignore-unfixed flags. This is a measured result for the database at build time, not a permanent assertion that Alpine is safer. Rebuilds must keep failing when newly disclosed HIGH/CRITICAL vulnerabilities appear.

## 4. Resolve one offline provider unknown through a source contract

AWS provider 6.73.0 marks an omitted DynamoDB secondary-index set unknown for a new table. The offline checker accepts an empty set only for the fixed, fingerprinted module, exact new-table address and no restore/import source. It preserves the original plan, rejects changed sources and leaves other unknowns intact. This narrow normalization is also reused by the local online runner, which replaces the offline context with fresh regional inventory and validates account, region and runtime-role ownership before applying the shared policy. The offline checker alone remains insufficient for deployment approval.

## 5. Use current Kyverno CEL policy APIs and a native availability guard

Kyverno 1.20 no longer enforces legacy ClusterPolicy rules. Runtime/image policies use its current CEL APIs, with actual acceptance/rejection tests. Image verification uses the exact workflow certificate subject and signed publisher annotations because this API does not expose all certificate extension selectors. The independent release verifier also checks source-repository/source-SHA certificate information.

An outage drill discovered that a graceful zero-replica shutdown deletes managed webhooks. A native Kubernetes admission policy now blocks that transition and deployment deletion. The real outage test keeps desired replicas one, stops the old pod with an unschedulable Recreate rollout, verifies rejection and restores the exact configuration. This preserves useful fail-closed behavior while making administrator powers and availability tradeoffs explicit.

## 6. Keep local infrastructure small and claims narrow

One kind node and one admission replica fit the 16 GB laptop. Optional Argo components are scaled to zero, service resources are bounded, and API/HTTP access is loopback-only. This is not high availability. NetworkPolicy enforcement is deliberately not claimed with the default kind CNI. Use a real enforcing CNI and test connectivity before adding that claim.

## 7. Keep the owner-selected personal Free Plan

The owner explicitly declined Paid Plan/advanced activation. The managed account denies identity-provider operations, but permits custom runtime roles under `/paved-road/`. The private state bucket and runtime boundaries have been applied successfully. GitHub OIDC remains unavailable; no static AWS keys are stored in GitHub.

The selected cloud profile is a local, trusted-operator workflow. Windows AWS CLI login supplies automatically refreshed temporary credentials through a private credential process consumed by the WSL SDK/OpenTofu. The runner validates account/Free Plan/credits, signed release identity, exact saved-plan digest, package hash, and fresh regional capacity. GitHub CI produces signed artifacts; the operator explicitly plans/applies cloud changes. This is not unattended AWS CD or an IAM boundary against the owner.

```mermaid
flowchart LR
    Repo[Service repository] --> CI[Read-only tests and scans]
    CI --> Release[Signed ZIP, images and SBOMs]
    Release --> Verify[Local release verifier]
    Login[Personal AWS CLI login] --> Session[Refreshing temporary session]
    Session --> Plan[OpenTofu saved plan]
    Verify --> Plan
    Inventory[Fresh AWS regional inventory] --> Gate[Policy and hash checks]
    Plan --> Gate
    Gate --> AWS[Authenticated Lambda and DynamoDB]
    Plan --> State[Private versioned S3 state]
    Release --> GitOps[Local Argo CD and Kyverno]
```

The operator's managed owner role is broader than the runtime roles. A local lock serializes this runner, while S3 locking protects each state key; neither excludes console changes or deployments from another host. Credits, reserved concurrency and provisioned capacity reduce exposure without proving zero cost.
