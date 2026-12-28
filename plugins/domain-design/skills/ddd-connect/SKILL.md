---
name: ddd-connect
description: >-
  Runs DDD Step 5 (Context Mapping) to define upstream/downstream relationships
  and DDD integration patterns (Customer-Supplier, Conformist, ACL, OHS,
  Published Language, Shared Kernel, Separate Ways, Partnership) between
  bounded contexts in research/ddd/05-context-map.md. Use after strategic
  classification to map how contexts communicate (e.g. "DDD Step 5", "map the
  contexts", "draw the context map"). Do not use for creating sub-domains (use
  ddd-decompose) or Bounded Context/Aggregate canvases (use ddd-define).
metadata:
  category: ddd
  arguments: "[domain-name]"
---

# DDD Step 5: Connect (Context Mapping)

Define upstream/downstream relationships, translation boundaries, and concrete transport mechanisms between bounded contexts.

```text
01–03 → 04 Strategize → [05 Connect] → 06 Define → 07 Plan
03-sub-domains + 04-strategy → Pick pattern per pair → Context map → 05-context-map.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Require Steps 3 & 4** | Stop cleanly if `03-sub-domains.md` or `04-strategy.md` is missing—never invent context boundaries. |
| **Protect Core domains** | Generic → Core edges almost always need an **Anti-Corruption Layer (ACL)**. Use **Open Host Service (OHS)** for 3+ consumers. |
| **No shared model? Separate.** | When teams have conflicting models and no shared language, recommend **ACL** or **Separate Ways**. |
| **Preserve IDs & transport** | Keep `E#`/`C#` IDs from `02-event-catalog.md` and name the real mechanism (events, HTTP API, queue). |

## Workflow

### 1. Read prerequisites
- **Do**: Read `research/ddd/04-strategy.md`, `03-sub-domains.md`, and `02-event-catalog.md`.
- **Gate**: Stop if `03-sub-domains.md` or `04-strategy.md` is missing.

### 2. Identify context pairs
- **Do**: Recap the 8 patterns (`Partnership`, `Customer-Supplier`, `Conformist`, `ACL`, `OHS`, `Published Language`, `Shared Kernel`, `Separate Ways`). Derive every `upstream → downstream` pair from shared events/flows.

### 3. Define each relationship
- **Gate**: For each pair, present direction, shared events, and friction; ask the user to choose the fitting pattern (highlighting top 3–4 options plus the rest). Record payload format, translation/ACL rules, and transport mechanism.

### 4. Diagram, confirm & write `research/ddd/05-context-map.md`
- **Do**: Draw a labeled Mermaid context map and confirm accuracy.
- **Artifact**: `research/ddd/05-context-map.md` (diagram, relationship rationale, integration summary, ACL specs).

### 5. Hand off
- Summarize relationship count, patterns used, and ACL count; suggest `ddd-define` (Step 6).
