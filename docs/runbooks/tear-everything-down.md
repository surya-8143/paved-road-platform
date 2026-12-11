# Runbook: tear everything down

Order matters. Remove the service workloads first, then local clusters. Bootstrap state is removed last, and only through a separately reviewed procedure. References: [AWS_BOOTSTRAP.md](../AWS_BOOTSTRAP.md), [OPERATIONS.md](../OPERATIONS.md), [KUBERNETES.md](../KUBERNETES.md).

## AWS service stack (per service)

```powershell
.\scripts\Invoke-FreePlan.ps1 -Action destroy-plan -AccountId <account> -Service demo
.\scripts\Invoke-FreePlan.ps1 -Action destroy -AccountId <account> -Service demo -PlanSha256 <reviewed-hash>
.\scripts\Invoke-FreePlan.ps1 -Action audit -AccountId <account> -Service demo   # expect not_deployed
```

The deletion-only gate removes exactly the six service resources: Lambda, URL, table, log group and two alarms. It refuses anything else. Record the result in `docs/evidence/`, following [aws-demo-cleanup-2026-11-29.json](../evidence/aws-demo-cleanup-2026-11-29.json).

## Retained on purpose

The bootstrap state bucket, runtime roles, SNS topic, email subscription and USD 1 budget survive a service destroy.

1. Back up the bootstrap state first with `scripts/Backup-BootstrapState.ps1 -AccountId <account>`.
2. Remove those resources only with a separately reviewed plan, alerts stack first.
3. Unregister the weekly audit with `scripts/Register-WeeklyAudit.ps1 -AccountId <account> -Service demo -Remove`.

## Local Kubernetes

```bash
kind delete cluster --name paved-road
```

This removes only the project cluster. It does not delete GHCR packages, Git repositories or other Docker containers.
