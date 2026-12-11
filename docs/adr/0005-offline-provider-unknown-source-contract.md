# 0005. Resolve one offline provider unknown through a source contract

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 4 on 2026-12-11; wording unchanged)

AWS provider 6.73.0 marks an omitted DynamoDB secondary-index set unknown for a new table. The offline checker accepts an empty set only for the fixed, fingerprinted module, exact new-table address and no restore/import source. It preserves the original plan, rejects changed sources and leaves other unknowns intact. This narrow normalization is also reused by the local online runner, which replaces the offline context with fresh regional inventory and validates account, region and runtime-role ownership before applying the shared policy. The offline checker alone remains insufficient for deployment approval.
