---
name: ddd-decompose
description: >-
  Runs DDD Step 3 (Decompose) to group an EventStorming catalog into cohesive
  sub-domains and bounded contexts using language shifts, pivotal events, and
  actor boundaries, writing research/ddd/03-sub-domains.md. Use after
  EventStorming when drawing bounded context boundaries (e.g. "DDD Step 3",
  "decompose the domain", "identify bounded contexts"). Do not use for
  EventStorming (use ddd-discover), Core/Supporting/Generic classification (use
  ddd-strategize), or context mapping (use ddd-connect).
metadata:
  category: ddd
  arguments: "[domain-name]"
---

# DDD Step 3: Decompose

Draw bounded context boundaries by spotting language shifts, pivotal events, and actor transitions in the EventStorming catalog.

```text
01 Align → 02 Discover → [03 Decompose] → 04 Strategize → 05 Connect → 06 Define → 07 Plan
02-event-catalog.md → Cluster by language & pivots → Validate boundaries → 03-sub-domains.md
```

## Rules & ID Continuity Contract

| Rule | Exact Contract / Why |
|---|---|
| **Require Step 2** | Stop cleanly if `research/ddd/02-event-catalog.md` is missing—direct the user to run `ddd-discover` first. |
| **Preserve IDs verbatim** | Reference exact `E#`, `C#`, `A#`, `P#`, `R#` IDs from `02-event-catalog.md`—never rename or renumber. |
| **Language splits contexts** | Overloaded nouns meaning different things across flows (e.g., `"Order"` in checkout vs fulfillment) are primary split signals. |
| **Preliminary strategy only** | Tag sub-domains provisionally; final Core/Supporting/Generic investment calls happen in `ddd-strategize`. |

## Workflow

### 1. Read prerequisites
- **Do**: Read `research/ddd/02-event-catalog.md` completely and `research/ddd/01-alignment.md` for business context.
- **Gate**: Stop if `02-event-catalog.md` is missing.

### 2. Cluster contexts & find boundary signals
- **Do**: Delegate to `ddd-context-analyzer` if supported (else analyze directly) to identify language clusters, pivotal events, colliding terms, and ambiguous boundary blocks.

### 3. Validate boundaries one by one
- **Gate**: Present each candidate context (exact IDs, core vocabulary, boundary signal) and ask: *correct* / *misplaced blocks* / *split* / *merge*. Confirm pivotal events (`from → to` transitions) and ambiguous blocks (place in A, place in B, or duplicate with distinct meaning + rationale).

### 4. Diagram & write `research/ddd/03-sub-domains.md`
- **Artifact**: Valid Mermaid sub-domain map + bounded contexts, core vocabulary, pivotal events, colliding terms, and boundary decisions.

### 5. Hand off
- Summarize context counts and pivotal events; suggest `ddd-strategize` (Step 4).
