---
name: ddd-discover
description: >-
  Runs DDD Step 2 (EventStorming) to extract past-tense domain events,
  imperative commands, actors, policies, read models, and hotspots from
  research/ddd/01-alignment.md and the source PRD into
  research/ddd/02-event-catalog.md. Use after alignment when mapping the domain
  event timeline and failure paths (e.g. "DDD Step 2", "eventstorm this",
  "extract domain events"). Do not use for business alignment (use ddd-align),
  clustering events into bounded contexts (use ddd-decompose), or running all
  7 DDD steps (use ddd).
metadata:
  category: ddd
  arguments: "[prd-file-path]"
---

# DDD Step 2: Discover (EventStorming)

Extract causal domain building blocks and assign the stable IDs (`E#`, `C#`, `A#`, `P#`, `R#`) carried through every downstream DDD artifact.

```text
01 Align → [02 Discover] → 03 Decompose → 04 Strategize → 05 Connect → 06 Define → 07 Plan
01-alignment.md + PRD → Extract blocks & IDs → Walk flows + failure paths → 02-event-catalog.md
```

## Rules & ID Continuity Contract

| Rule | Exact Contract / Why |
|---|---|
| **Require Step 1** | Stop cleanly if `research/ddd/01-alignment.md` (and source PRD) is missing—never invent an event catalog. |
| **Stable ID prefixes** | `E1…` Events (past tense: `OrderPlaced`), `C1…` Commands (imperative: `PlaceOrder`), `A1…` Actors, `P1…` Policies (`whenever X, do Y`), `R1…` Read Models. IDs never change or renumber in Steps 3–7. |
| **Every command can fail** | Record explicit failure/rejection events (e.g. `PaymentDeclined`) instead of happy-path-only flows. |
| **Hotspots over guesses** | Flag conflicting business rules as hotspots/open questions rather than silently picking a rule. |
| **Preliminary aggregates** | Treat aggregates as provisional notes—bounded context decomposition happens in Step 3. |

## Workflow

### 1. Read prerequisites
- **Do**: Check git branch/commit. Read `research/ddd/01-alignment.md` and its `source:` PRD in full.
- **Gate**: Stop and ask for a PRD or to run `ddd-align` first if neither exists.

### 2. Extract building blocks
- **Do**: Delegate to `ddd-event-discoverer` if supported (else extract directly). Assign sequential `E#`, `C#`, `A#`, `P#`, `R#` IDs plus provisional aggregates and hotspots.

### 3. Walk flows & resolve hotspots
- **Do**: Present flows chronologically (`Actor → Command → Event → Policy`) in small digestible chunks—never one giant dump.
- **Gate**: Confirm ordering, triggers, and failure paths. For each hotspot/gap, ask the user to fill it in, mark out of scope, or flag for research.

### 4. Diagram & write `research/ddd/02-event-catalog.md`
- **Artifact**: Valid Mermaid timeline/flow diagram + tables for Events, Commands, Actors, Policies, Read Models, preliminary Aggregates, Hotspots, and Open Questions.

### 5. Hand off
- Summarize counts (events, commands, actors, policies, read models, hotspots resolved, open questions) and suggest `ddd-decompose` (Step 3).
