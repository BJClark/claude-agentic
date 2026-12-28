---
name: improve-codebase-architecture
description: >-
  Identifies deepening opportunities where clusters of shallow, coupled modules
  can collapse into a single deep module behind a small interface, grills the
  chosen candidate, optionally compares alternative interfaces, and hands it
  off as a Linear ticket or draft. Skips previously rejected ideas and records
  new rejections and durable choices as MADR decision records. Use for
  architecture reviews, hard-to-test code, or refactoring audits (e.g. "improve
  architecture", "what's shallow in src/payments", "deepen X"). Do not use for
  single-PR checklist critique (use critique) or factual code mapping without
  recommendations (use research-codebase).
compatibility: Uses git; optional subagent delegation, Linear MCP, and grill-me/write-artifact skills.
metadata:
  category: research
  arguments: "[scope-path]"
  recommended-tier: high
---

# Improve Codebase Architecture

Find clusters of shallow modules that should become one **deep module**—a small interface hiding a richer implementation—then grill the top candidate, record decisions/rejections, and hand off to ticketing or `tech-spec`.

```text
Load arch vocab & exclusions → Walk & verify candidates → Pick (or record rejection)
  → Grill via grill-me → Design twice* → Ticket/draft + records → Next candidate (≤2 walks)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Two vocabularies** | Structural words from [glossary/arch.yml](glossary/arch.yml) (`Module`, `Interface`, `Implementation`, `Depth`, `Seam`, `Adapter`, `Leverage`, `Locality`—avoid `component`/`service`/`API`/`boundary`). Domain names from project glossary. |
| **Rejected stays rejected** | Never re-propose a `status: rejected` record from `research/decisions/` (or `.jeff/decisions/`); list it as excluded with its ID. |
| **Read-only on code & glossary** | Never edit production code or glossary files; persist rejections and confirmed choices only via `write-artifact`. |
| **Verify walker claims** | Read load-bearing cited lines and check dependency categories before presenting candidates. |

## Workflow

### 1. Load vocabulary & priors
- **Do**: Check git context and `status: rejected` records. Read [glossary/arch.yml](glossary/arch.yml), [references/LANGUAGE.md](references/LANGUAGE.md), [references/DEEPENING.md](references/DEEPENING.md), project glossary, decision frontmatter (building exclusion list), DDD canvases, and `.jeff/` outcomes if present. Summarize in 3–4 lines.
- **Gate**: Without a scope path, suggest the dominant top-level folder and ask to walk it, the whole repo, or cancel.

### 2. Walk & verify candidates
- **Do**: Follow [references/WALK.md](references/WALK.md) to collect up to 8 candidates. Read cited lines, confirm dependency category, drop exclusions, and clear unsupported context conflicts. Stop plainly if nothing survives.

### 3. Present, pick or reject
- **Gate**: Brief candidates (shape, category, wins, risk, effort, conflicts, binding IDs) + 1-line exclusions + top recommendation. Ask to pick one of top 3 or reject/skip. For lasting rejections, offer to write `status: rejected` via `write-artifact` (args in [references/TICKET.md](references/TICKET.md)). Resolve any context conflict before grilling.

### 4. Grill & optional design-it-twice
- **Do**: Pass a 3–5 paragraph brief to `grill-me` (`orchestrated: <brief>`). Merge findings (`Resolved`/`Amendments` update shape; `Deferred`/`New open questions` go to ticket; invalidating conflict returns to Step 3). If 2+ interface questions remain, ask whether to run **Design it twice** ([references/INTERFACE-DESIGN.md](references/INTERFACE-DESIGN.md), up to 3 passes) or keep the sketch.

### 5. Handoff & loop
- **Gate**: Ask (1) next step (`linear` + `improve-issue`, `tech-spec`, save draft, or stop), (2) which grill decision candidates to persist via `write-artifact`, (3) send drift rows to `ubiquitous-language`. Execute records first, then ticket/draft ([references/TICKET.md](references/TICKET.md)), then glossary. Offer next candidate, second walk (max 2/session), or stop.
