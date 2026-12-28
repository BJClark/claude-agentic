---
name: ddd-plan
description: >-
  Runs DDD Step 7 (Plan) to convert completed DDD artifacts in research/ddd/
  (01 through 06) into one phased implementation plan per bounded context under
  plans/YYYY-MM-DD-ddd-context.md, ordered by Core Domain priority and ready
  for implement-plan. Use after DDD canvases are complete (e.g. "DDD Step 7",
  "turn DDD canvases into plans", "plan DDD implementation"). Do not use for
  planning a single ticket or tech spec (use create-plan) or writing canvases
  (use ddd-define).
metadata:
  category: ddd
  arguments: "[domain-name]"
---

# DDD Step 7: Plan (DDD to Implementation)

Convert completed DDD discovery artifacts into incremental, testable implementation plans compatible with `implement-plan`—one plan per bounded context, ordered by strategic priority.

```text
01 Align → 02 Discover → 03 Decompose → 04 Strategize → 05 Connect → 06 Define → [07 Plan]
01–06 artifacts → Confirm Core-first sequence → Map & phase → plans/YYYY-MM-DD-ddd-<context>.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Require all 6 priors** | Stop cleanly if any of `01-alignment.md` through `06-canvases.md` is missing—never fabricate plans without canvases. |
| **One plan per context** | Keep each bounded context in its own `plans/YYYY-MM-DD-ddd-<context>.md` file. |
| **Strategy governs build** | Apply CQRS/ES only where `04-strategy.md` justifies it; reflect buy/configure decisions for Generic sub-domains instead of custom builds. |
| **Plan shape & tracing** | Use `## Phase N:` headings + separate `- [ ]` **Automated** and **Manual** checkboxes. Trace every phase back to exact `E#`/`C#` IDs, canvases, and context-map edges. |

## Workflow

### 1. Read all prerequisites
- **Do**: Read `research/ddd/01-alignment.md` through `06-canvases.md` completely.
- **Gate**: Stop and report the missing step if any file is absent.

### 2. Confirm implementation sequence
- **Do**: Order from `04-strategy.md`: **Core** → **Supporting** → **Generic** (buy/configure where indicated).
- **Gate**: Confirm order (keep, reorder, or skip contexts).

### 3. Map artifacts & confirm phase outlines
| DDD Artifact | Plan Section |
|---|---|
| `01-alignment.md` | Overview, Desired End State, NOT Doing |
| `02-event-catalog.md` | Domain model phases (`E#`/`C#`) |
| `03-sub-domains.md` | Per-plan scope |
| `04-strategy.md` | Architecture & build/buy decisions |
| `05-context-map.md` | Integration phases & ACLs |
| `06-canvases.md` | Aggregates, invariants, state machines, tests |
- **Gate**: Present concise phase outlines per context and confirm.

### 4. Write plans & summarize
- **Artifact**: Create `plans/` if missing; write one plan per context (`plans/YYYY-MM-DD-ddd-<context>.md`; detailed for Core, lean for Supporting/Generic). Ask final review.
- Present a summary table (`Plan | Context | Architecture | Phases`), recommended order, and next step: `implement-plan plans/YYYY-MM-DD-ddd-<first>.md`.
