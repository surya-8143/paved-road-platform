# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-11

## Context

Decisions were first collected in one file, `docs/ARCHITECTURE_DECISIONS.md` (last updated 2026-11-21). One file makes it hard to link to a single decision, see when it changed or record that it was superseded.

## Decision

Each decision lives in its own numbered file under `docs/adr/`. `docs/ARCHITECTURE_DECISIONS.md` stays as a short index. A record states facts that the repository or its dated evidence supports. Live acceptance results stay in [PROJECT_STATUS.md](../PROJECT_STATUS.md).

A superseded record is not deleted. Its status changes to `Superseded by NNNN`, and the new record links back to it.

## Template

```markdown
# NNNN. Title in the imperative

- Status: Proposed | Accepted | Superseded by NNNN
- Date: YYYY-MM-DD

## Context
What forces the decision, with links to evidence.

## Decision
What was chosen.

## Consequences
What becomes easier, what becomes harder, and what is deliberately not claimed.
```

## Consequences

Numbers are never reused. Records 0002-0008 keep the original wording of the seven decisions from `ARCHITECTURE_DECISIONS.md`. Records 0009-0012 write down choices that the code and evidence already implemented but the original file did not explain.
