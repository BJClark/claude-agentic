---
name: ddd-define
description: >-
  Runs DDD Step 6 (Define) to produce formal Bounded Context Canvases and
  Aggregate Design Canvases with enforced invariants, commands, events, and
  Mermaid stateDiagram-v2 lifecycles in research/ddd/06-canvases.md. Use after
  context mapping when formalizing context and aggregate contracts (e.g. "DDD
  Step 6", "write the BC canvas", "define aggregates", "create DDD canvases").
  Do not use for context mapping (use ddd-connect) or converting canvases into
  implementation plans (use ddd-plan).
metadata:
  category: ddd
  arguments: "[domain-name]"
---

# DDD Step 6: Define (Canvases)

Produce formal Bounded Context Canvases and Aggregate Design Canvases sized to each context's strategic classification.

```text
01–04 → 05 Connect → [06 Define] → 07 Plan
01–05 artifacts → Scope check → Core-first canvases (1 by 1) → 06-canvases.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Require all 5 priors** | Stop cleanly if any of `01-alignment.md` through `05-context-map.md` is missing—never fabricate contexts. |
| **Never invent invariants** | Write **`[INSUFFICIENT DATA]`** whenever a business rule or state transition is unconfirmed. |
| **One canvas at a time** | Walk **Core contexts first**; confirm every aggregate canvas individually before moving on. |
| **Valid state diagrams** | Use Mermaid `stateDiagram-v2` with explicit `[*]` start/end transitions. |
| **Cross-artifact parity** | Keep `E#`/`C#`/`A#`/`P#`/`R#` IDs identical to `02-event-catalog.md`, inbound/outbound edges matching `05-context-map.md`, and canonical terms matching `research/glossary/` (if present). |

## Workflow

### 1. Read prerequisites & confirm scope
- **Do**: Read `01-alignment.md` through `05-context-map.md` completely (plus `research/glossary/` if present). Propose depth from `04-strategy.md`:
  - **Core**: Full BC Canvas + full Aggregate Design Canvas per aggregate
  - **Supporting**: Full BC Canvas + abbreviated Aggregate Canvas
  - **Generic**: Abbreviated BC Canvas only
- **Gate**: Confirm canvas scope before drafting.

### 2. Draft & validate canvases (Core first)
- **Do**: Delegate drafting to `ddd-canvas-builder` if supported (else draft directly).
  1. Present **Bounded Context Canvas** (Name, Purpose, Classification, Architecture, Ubiquitous Language, Business Rules, Inbound/Outbound Communication) → confirm.
  2. For Core/Supporting, present **every Aggregate Design Canvas** one at a time (Enforced Invariants, Handled Commands, Created Events, `stateDiagram-v2`, testable Correctness Criteria) → confirm each before advancing.

### 3. Write `research/ddd/06-canvases.md` & hand off
- **Artifact**: `research/ddd/06-canvases.md` with all validated canvases, `[INSUFFICIENT DATA]` gap list, and decisions made.
- Summarize counts (BC canvases, aggregates, state diagrams, data gaps) and suggest `ddd-plan` (Step 7).
