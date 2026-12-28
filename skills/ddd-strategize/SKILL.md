---
name: ddd-strategize
description: >-
  Runs DDD Step 4 (Strategize) to classify sub-domains as Core, Supporting, or
  Generic on a Core Domain Chart (differentiation vs model complexity) and
  record build/buy/architecture decisions in research/ddd/04-strategy.md. Use
  after decomposition to prioritize investment across bounded contexts (e.g.
  "DDD Step 4", "Core Domain Chart", "classify subdomains"). Do not use for
  decomposing events (use ddd-decompose), mapping integration edges (use
  ddd-connect), or feature-level approach comparisons (use tech-spec).
metadata:
  category: ddd
  arguments: "[domain-name]"
---

# DDD Step 4: Strategize

Plot each sub-domain on a **Core Domain Chart** (Business Differentiation × Model Complexity) so architecture effort and build-vs-buy decisions follow business leverage.

```text
01 Align → 02 Discover → 03 Decompose → [04 Strategize] → 05 Connect → 06 Define → 07 Plan
03-sub-domains.md → Rate each context → Core Domain Chart → 04-strategy.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Require Step 3** | Stop cleanly if `research/ddd/03-sub-domains.md` is missing—never invent sub-domains. |
| **Core domains are rare** | Challenge claims that everything is Core; most systems have 1–2 true Core domains. |
| **User decides ratings** | Present the framework and context evidence; let the user choose `High` / `Medium` / `Low` on both axes. |
| **Architecture follows strategy** | Reserve CQRS/ES for justified high-complexity Core domains; buy/CRUD Generic sub-domains. |
| **Preserve IDs** | Keep exact `E#`, `C#`, etc. ID references from `02-event-catalog.md`. |

## Workflow

### 1. Read prerequisites
- **Do**: Read `research/ddd/03-sub-domains.md` completely and `research/ddd/01-alignment.md` for value propositions.
- **Gate**: Stop if `03-sub-domains.md` is missing.

### 2. Classify each sub-domain interactively
- **Do**: Brief the quadrants:
  - High diff + High complexity → **Core Domain** (invest heavily; full DDD / optional CQRS/ES)
  - High diff + Low complexity → **Core Domain, simpler** (rich domain model, standard persistence)
  - Low diff + High complexity → **Supporting** (consider buying/adapting)
  - Low diff + Low complexity → **Generic** (CRUD or off-the-shelf)
- **Gate**: Rate **Differentiation** and **Complexity** (`High` / `Medium` / `Low`) per context, one at a time.

### 3. Chart & confirm strategy summary
- **Do**: Build a Mermaid `quadrantChart` and summary table (classification, architecture, build/buy stance, investment, build order: Core → Supporting → Generic).
- **Gate**: Confirm or reclassify before writing.

### 4. Write `research/ddd/04-strategy.md` & hand off
- **Artifact**: `research/ddd/04-strategy.md` with chart, classifications, rationale, architecture decisions, and implementation priority. Suggest `ddd-connect` (Step 5).
