---
name: ddd-align
description: >-
  Runs DDD Step 1 (Align) to understand the business domain from a PRD, spec,
  or product description—extracting purpose, actors, value propositions, core
  workflows, constraints, and revenue model into research/ddd/01-alignment.md.
  Use when starting domain alignment before EventStorming (e.g. "DDD Step 1",
  "align on the business domain", "understand this product from the PRD"). Do
  not use for EventStorming (use ddd-discover) or running all 7 DDD steps (use
  ddd).
metadata:
  category: ddd
  arguments: "[prd-file-path | description]"
---

# DDD Step 1: Align & Understand

Establish a shared business understanding before EventStorming or technical modeling.

```text
[01 Align] → 02 Discover → 03 Decompose → 04 Strategize → 05 Connect → 06 Define → 07 Plan
PRD / description → Business Domain Summary → User validation → research/ddd/01-alignment.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Business language only** | Keep architecture, storage, APIs, and frameworks out of `01-alignment.md`. |
| **Order value propositions** | Ranking drives Core vs Supporting vs Generic classification later in `ddd-strategize`. |
| **No invented domains** | Without a PRD or system description, stop and ask before writing any artifact. |
| **Explicit exclusions** | Always include `## Out of Scope`, `## Assumptions`, and `## Open Questions`. |

## Workflow

### 1. Read source material
- **Do**: Check git branch/commit if in a git repo. Read the PRD and any linked docs completely; extract purpose, actors/roles, ranked value propositions, core workflows, constraints/SLAs, revenue model, and out-of-scope items.
- **Gate**: If no PRD path or description was provided, ask for one and wait.

### 2. Summarize & validate
- **Do**: Present a crisp **Business Domain Summary** plus **Assumptions** and **Open Questions**.
- **Gate**: Ask whether it is accurate, needs corrections, or has major gaps; iterate until confirmed.

### 3. Write `research/ddd/01-alignment.md`
- **Do**: Create `research/ddd/` if needed and write `01-alignment.md` with frontmatter (`ddd_step: 1`, `ddd_step_name: Align & Understand`, `domain`, `date`, `status: complete`, `source: <path or 'conversational'>`) and sections `## Business Context`, `## Out of Scope`, `## Assumptions`, `## Open Questions`.
- **Artifact**: `research/ddd/01-alignment.md`.

### 4. Hand off
- Suggest `ddd-discover` (Step 2: EventStorming), or `ddd` to run the rest of the workflow.
