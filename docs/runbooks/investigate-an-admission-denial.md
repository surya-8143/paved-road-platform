# Runbook: investigate an admission denial

Two gates can deny a change. The infrastructure plan gate uses Conftest/Rego. The Kubernetes admission gate uses Kyverno plus a native ValidatingAdmissionPolicy. References: [GATE_EVIDENCE.md](../GATE_EVIDENCE.md), [KUBERNETES.md](../KUBERNETES.md), [THREAT_MODEL.md](../THREAT_MODEL.md).

## Infrastructure plan denied

1. Open the failed `Validate infrastructure without AWS access` step, or reproduce it locally in WSL:
   ```bash
   bash scripts/check_infrastructure.sh && python3 scripts/check_plan.py build/offline-plan.json
   ```
2. Every denial names a resource address. Find the matching `deny` rule in `policy/plan.rego`. Limits live in `policy/guardrails.json`.
3. `Resource type is not approved` means the stack is trying to create something outside the allowlist, such as IAM, NAT or API Gateway. Remove it. Do not extend the allowlist without an ADR.
4. `Public function URL has no registered exception` or `Public URL exception ...` means a public URL needs a reviewed entry in `public_exceptions`. The entry needs a justification of at least 10 non-blank characters, a platform PR link and a future expiry. See [ADR 0010](../adr/0010-function-url-with-iam-auth.md).
5. `Security-critical field remains unknown` means the plan could not resolve a value. Fix the input. Do not resolve it by hand.
6. A module source change fails `check_plan.py` until `approved_module_sha256` is reviewed and updated.

## Kubernetes admission denied

1. Read the message from `kubectl --context kind-paved-road apply --dry-run=server -f <file>`.
2. Unsigned image, wrong signer or tag instead of digest: verify the release with `scripts/verify_release.py`, then pin the signed digest in `gitops/`.
3. Pod security (resources, read-only root filesystem, capabilities, tokens): fix the manifest. Do not exempt the namespace.
4. A zero-replica or delete on Kyverno is blocked on purpose by `kubernetes/admission-availability.yaml`.
5. Re-run `scripts/test_admission.py` to confirm the gate still accepts and rejects as recorded.
