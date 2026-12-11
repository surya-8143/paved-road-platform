# 0007. Keep local infrastructure small and claims narrow

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 6 on 2026-12-11; wording unchanged)

One kind node and one admission replica fit the 16 GB laptop. Optional Argo components are scaled to zero, service resources are bounded, and API/HTTP access is loopback-only. This is not high availability. NetworkPolicy enforcement is deliberately not claimed with the default kind CNI. Use a real enforcing CNI and test connectivity before adding that claim.
