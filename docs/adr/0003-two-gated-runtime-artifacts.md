# 0003. Two independently gated runtime artifacts

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 2 on 2026-12-11; wording unchanged)

Containers support local Kubernetes; a deterministic Python 3.12 ZIP supports the planned Lambda path. Container scanning cannot stand in for Lambda-package scanning: their Linux distributions, wheels and dependency inventories differ. Both artifacts have their own smoke/security gates and a signed manifest ties the release together. Native AMD64/ARM64 jobs avoid claiming an architecture was tested under a different native runtime.
