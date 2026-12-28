---
name: grill-me
description: >-
  Interrogates and stress-tests a plan, tech spec, ticket, PR, or design by
  walking through undecided branches one question at a time with a recommended
  answer for each. Closes branches already settled by code, DDD canvases,
  glossary, or accepted decision records, surfaces vocabulary drift, and
  optionally persists durable choices as MADR decision records. Use when
  hardening a draft or poking holes in assumptions (e.g. "grill me on this
  spec", "stress-test my plan", "what haven't we decided yet"). Do not use for
  writing a full tech spec (use tech-spec), checklist code critique (use
  critique), or verifying finished code against a plan (use validate-plan).
compatibility: Uses git; optional Linear MCP for tickets, gh CLI for PRs, and subagent support for tree extraction.
metadata:
  category: planning
  arguments: "[artifact-path | ticket-id | pr-number | topic]"
---

# Grill Me

Force every un-made choice in a plan, spec, ticket, or design into the open—one question at a time, always with a recommended answer and `defer`.

```text
Quick (>15 open): Load priors → Decision tree → Top ~8 by blast radius → Summary → Handoff
Full:             Load priors → Decision tree → Walk all open branches → Write decisions/outcomes*
                  (*orchestrated mode returns findings block only and writes nothing)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **One question per turn** | Brief in 1–3 sentences (why load-bearing + recommendation + trade-offs), then offer short standalone options + `defer`. Only Step 5's handoff batches questions. |
| **Settled stays settled** | If code, a DDD canvas, glossary, or accepted decision answers a branch, cite it and skip asking. If the artifact *contradicts* an accepted record/canvas, ask **keep / supersede / defer**. |
| **Glossary is authority** | Cite `altLabel`/`hiddenLabel` matches instead of re-asking; send drift rows to `ubiquitous-language` (never edit glossary files here). |
| **Orchestrated = read-only** | When invoked by another skill (or prefixed `orchestrated:`), return the [references/outcomes.md](references/outcomes.md) block with every heading (`(0)` when empty) and write nothing. |
| **Decisions via `write-artifact`** | Persist only user-selected durable candidates (max 4, no naming choices); unconfirmed runs use `status: proposed`, `decision-makers: [claude]`, and skip superseding. |

## Workflow

### 1. Resolve input & load priors
- **Do**: Check git context and existing prior folders (`research/`, `.jeff/`). Resolve in order: ticket ID (Linear) → PR number/URL (`gh pr view`) → `.md` path → prose/topic → active draft (else ask what to grill and wait). Read artifact + linked docs, glossary schemes, decision frontmatter (plus relevant accepted bodies), DDD canvases, and `.jeff/` files silently. Summarize the **domain frame** in 4–6 lines.

### 2. Build & verify decision tree
- **Do**: Find branches that are unresolved, implied, contradicted by code, using `hiddenLabel`/missing terms, violating a canvas/decision/hypothesis, or sitting on an unowned aggregate/context boundary. Spot-read every cited `settled_by` line yourself and count remaining open branches (`settled_by: null`).
- **Gate (if >15 open)**: Offer **Top ~8 by blast radius** (recommended), **Grill all**, or **Pick a subtree**.

### 3. Walk open branches (1 per turn)
- **Do**: Walk in dependency order: contradictions → **keep / supersede / defer**; settled → cite & skip; open vocabulary drift → ask & log drift row; boundaries → lead with concrete scenario (*"when Alice partially refunds order #42, which context publishes?"*). If an answer invalidates a parent choice, ask whether to rewind or branch.

### 4. Summarize & hand off
- **Do**: Group under stable headings: **Resolved**, **Deferred** (with forcing function), **New open questions**, **Vocabulary drift**, **Strategic conflicts**, **Decision candidates** (up to 4).
- **Orchestrated**: Return findings block from [references/outcomes.md](references/outcomes.md) and stop.
- **Standalone Gate**: Ask in one batch: (1) where to save outcomes (append `## Grill Outcomes`, new `research/YYYY-MM-DD-grill-<slug>.md`, comment, or skip), (2) which decision candidates to write via `write-artifact`, (3) whether to invoke `ubiquitous-language` with drift rows.
- **Artifact**: Records written first (updating only old record's `status: superseded` after a confirmed supersede), then outcomes citing new IDs and listing needed body edits under **Amendments**.

## Troubleshooting
- **User defers all choices**: Proceed with recommendations labeled `chosen by: claude`.
- **Non-interactive environment**: Stop and explain `grill-me` requires interactive answers.
- **Glossary vs canvas conflict**: Canvas wins for this grill; log a drift row for `ubiquitous-language`.
