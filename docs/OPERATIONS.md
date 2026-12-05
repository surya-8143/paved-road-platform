# Operations: alerts, drift, usage and cleanup

## Notifications

The December 5 test verified the alarm state transition, successful SNS publication and receipt in the owner's mailbox. A separate smoke after drift repair verified the persisted counter. [Dated evidence](evidence/aws-operations-2026-12-05.json)

`bootstrap/alerts` owns one project SNS topic, one owner-requested email subscription and a USD 1 monthly
account COST budget with actual-cost alerts above 80% and 100%. Credits are excluded so they do not hide
resource consumption. This budget covers the account, not just tagged project resources. It is delayed
monitoring, not a hard spending limit. The recipient, inputs, saved plans and state stay in the private WSL
workspace. Never commit them or print the recipient in public evidence.

Use `Invoke-FreePlan.ps1 -Action alerts-plan -AccountId <account>`, review the private plan and apply with
`-Action alerts-apply -PlanSha256 <reviewed-hash>`. Confirm the AWS email yourself. `-Action alerts-status`
reports confirmed/pending counts without exposing the address. Service planning enables the exact account/
region project topic after confirmation. Cleanup remains available even if email delivery is broken.

A CloudWatch ALARM proves threshold evaluation; a successful SNS action proves handoff; an email observed
in the owner's inbox proves receipt. Record these separately. Pending subscriptions cannot be individually
unsubscribed; deleting the topic removes them. Retain the small notification/bootstrap stack intentionally
or review its separate teardown. Destroying a service does not destroy the account budget or topic.

## Read-only checks

```powershell
.\scripts\Invoke-FreePlan.ps1 -Action audit -AccountId <account> -Service demo
```

The audit uses paginated Free Tier usage, flags actual usage above 80%, reports current credits, and plans
with refresh and no apply. It writes a separate private `audit.tfplan` so it cannot replace an approved
`saved.tfplan`. Denied/unknown reads fail; they are never reported as zero usage. After a recorded teardown,
it checks for unexpectedly remaining service resources and reports `not_deployed`, not a healthy deployment.

The operator registered a Windows task for Mondays at 09:00 local time. Reproduce it with
`scripts/Register-WeeklyAudit.ps1 -AccountId <account> -Service demo`. The same command with
`-Remove` unregisters it. Windows runs it on the signed-in user's workstation and catches up after a
missed trigger. An expired AWS session produces a failed task and a private log. Authentication
and service repair stay under the operator's control.

The task records details under `%LOCALAPPDATA%/PavedRoad/Audits/<account>/<service>`. Drift or usage
above 80% opens a project GitHub issue with a generic finding and service name. It reuses an existing
open issue with the same title. The task needs the operator's GitHub CLI login to file issues.
Exit 0 means the audit completed without findings, 2 means findings need attention and 1 means the
check or notification failed. An empty usage response means the API returned zero rows for inspection.

## Recovery

A service `apply` now runs authenticated HTTP/persistence smoke automatically. If smoke fails, the process
fails and evidence distinguishes `infrastructure_applied: true` from `passed: false`. Resources remain
available for inspection. Review a corrected or previous signed release and generate a fresh plan; no
unreviewed automatic rollback runs. For disposal, create and review `destroy-plan`, then `destroy` using
its exact hash. The service counter/logs are disposable. Bootstrap state and alert state remain private.
