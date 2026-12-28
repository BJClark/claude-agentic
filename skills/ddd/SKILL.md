---
name: ddd
description: >-
  Orchestrates the full 7-step Domain-Driven Design discovery workflow from
  business alignment through EventStorming, sub-domains, strategy, context map,
  canvases, and implementation plans, pausing for user confirmation between
  each step. Use when running or resuming end-to-end DDD discovery across all
  seven steps (e.g. "run the full DDD workflow", "resume DDD from
  research/ddd/"). Do not use when running a single DDD step alone (use
  ddd-align, ddd-discover, ddd-decompose, ddd-strategize, ddd-connect,
  ddd-define, or ddd-plan).
metadata:
  category: ddd
  arguments: "[prd-file-path]"
---

# DDD Full Workflow

Sequence all seven Domain-Driven Design steps interactively in the main session, pausing for user confirmation after each artifact before advancing.

```text
01 Align → 02 Discover → 03 Decompose → 04 Strategize
  → 05 Connect → 06 Define → 07 Plan (plans/YYYY-MM-DD-ddd-*.md)
  (gate after Steps 1–6; Step 7 is terminal)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Run inline** | Execute in the main session (never inside a non-interactive subagent) so every confirmation gate reaches the user. |
| **Preserve IDs end-to-end** | IDs assigned in Step 2 (`E#` events, `C#` commands, `A#` actors, `P#` policies, `R#` read models) pass unchanged through Steps 3–7—never renumber. |
| **Resume cleanly** | Check `research/ddd/0*.md` first; never overwrite completed steps without explicit user confirmation. |
| **Respect stop/redo** | Every gate offers **proceed**, **redo** with feedback (Steps 2–6), or **stop** with a summary. |

## Workflow

### 1. Check existing state
- **Do**: Search `research/ddd/0*.md`.
- **Gate**: If artifacts exist, list completed steps and ask to **resume from Step N** or **start fresh**. Otherwise begin Step 1 with the provided PRD path (or ask for one).

### 2. Run Steps 1–7 with gates
- **Do**: Run each step skill in order, show the artifact written, and gate before advancing (Steps 1–6):

| Step | Skill | Artifact |
|---|---|---|
| 1. Align | `ddd-align` | `research/ddd/01-alignment.md` |
| 2. Discover | `ddd-discover` | `research/ddd/02-event-catalog.md` |
| 3. Decompose | `ddd-decompose` | `research/ddd/03-sub-domains.md` |
| 4. Strategize | `ddd-strategize` | `research/ddd/04-strategy.md` |
| 5. Connect | `ddd-connect` | `research/ddd/05-context-map.md` |
| 6. Define | `ddd-define` | `research/ddd/06-canvases.md` |
| 7. Plan (terminal) | `ddd-plan` | `plans/YYYY-MM-DD-ddd-*.md` |

### 3. Summarize
- List all artifacts created under `research/ddd/` and `plans/`, pointing to `implement-plan plans/[date]-ddd-*.md`.
