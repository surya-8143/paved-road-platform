# Architecture decisions

Each decision is now a separate record in [`docs/adr/`](adr/). Records 0002-0008 keep the original text of this file as of 2026-11-21. Live acceptance results are tracked separately in [PROJECT_STATUS.md](PROJECT_STATUS.md).

| ADR | Decision |
| --- | --- |
| [0001](adr/0001-record-decisions.md) | Record architecture decisions (process and template) |
| [0002](adr/0002-separate-repositories.md) | Separate application, platform and consumer repositories |
| [0003](adr/0003-two-gated-runtime-artifacts.md) | Two independently gated runtime artifacts |
| [0004](adr/0004-patch-and-pin-container-base.md) | Patch and pin the container base based on observed findings |
| [0005](adr/0005-offline-provider-unknown-source-contract.md) | Resolve one offline provider unknown through a source contract |
| [0006](adr/0006-kyverno-cel-and-availability-guard.md) | Use current Kyverno CEL policy APIs and a native availability guard |
| [0007](adr/0007-small-local-infrastructure.md) | Keep local infrastructure small and claims narrow |
| [0008](adr/0008-keep-personal-free-plan.md) | Keep the owner-selected personal Free Plan |
| [0009](adr/0009-opentofu-for-infrastructure.md) | Use OpenTofu for infrastructure as code |
| [0010](adr/0010-function-url-with-iam-auth.md) | Serve the Lambda through a Function URL with AWS_IAM authentication |
| [0011](adr/0011-offline-first-checks.md) | Make every infrastructure check runnable offline first |
| [0012](adr/0012-local-operator-deploy-without-oidc.md) | Deploy from a local operator session instead of GitHub OIDC |
