# 0006. Use current Kyverno CEL policy APIs and a native availability guard

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 5 on 2026-12-11; wording unchanged)

Kyverno 1.20 no longer enforces legacy ClusterPolicy rules. Runtime/image policies use its current CEL APIs, with actual acceptance/rejection tests. Image verification uses the exact workflow certificate subject and signed publisher annotations because this API does not expose all certificate extension selectors. The independent release verifier also checks source-repository/source-SHA certificate information.

An outage drill discovered that a graceful zero-replica shutdown deletes managed webhooks. A native Kubernetes admission policy now blocks that transition and deployment deletion. The real outage test keeps desired replicas one, stops the old pod with an unschedulable Recreate rollout, verifies rejection and restores the exact configuration. This preserves useful fail-closed behavior while making administrator powers and availability tradeoffs explicit.
