# Architecture decision records

Write an ADR only for a decision that outlives the change that made it. One decision per file, named `0001-short-title.md`, in the short [MADR](https://adr.github.io/madr/) format:

```markdown
---
id: ADR-0001
type: adr
name: Keep sessions in PostgreSQL
status: proposed
---

# Keep sessions in PostgreSQL

## Context

What forces a decision.

## Decision

What we do.

## Consequences

What gets easier and what gets harder.
```

The status is `proposed`, `accepted`, `deprecated` or `superseded`. To replace a decision, write a new ADR with `supersedes: [ADR-0001]`. When it is accepted, set the old one to `superseded`.

## Spec header

Each spec in `openspec/specs/` starts with this header. `justified_by` is optional.

```yaml
---
id: SPEC-0001
type: spec
name: Sessions
justified_by: [ADR-0001]
---
```

## Checks

- `sara check` finds a broken link.
- `adr-check` finds a spec without a header, and a spec that relies on a decision that is not accepted.
- `sara query ADR-0001 --format mermaid` draws what a decision justifies.
