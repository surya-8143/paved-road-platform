# 0008. Keep the owner-selected personal Free Plan

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 7 on 2026-12-11; wording unchanged)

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
