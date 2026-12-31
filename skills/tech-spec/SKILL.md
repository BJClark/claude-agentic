---
name: tech-spec
description: >-
  Compares 2 to 4 genuinely distinct architectural approaches (including
  adopt-OSS / buy vs build) with a Scoping Brief, concrete numeric trade-offs,
  and a principles critique, then writes a durable Tech Spec in research/ linked
  to a MADR decision record in research/decisions/. Use after research-codebase
  and before create-plan whenever the open question is which way to build
  something (e.g. "tech spec for ENG-1234", "design doc for Y", "compare
  approaches", "buy vs build for X"). Do not use for phased implementation plans
  (use create-plan), read-only code mapping (use research-codebase), or casual
  one-question-at-a-time interviewing without a spec doc (use grill-me).
compatibility: Uses git; optional Linear MCP for tickets and gh CLI for PR inputs.
metadata:
  category: planning
  arguments: "[ticket-id | PR | research-doc | topic]"
  recommended-tier: high
---

# Tech Spec

Compare 2 to 4 genuinely distinct ways to build something (including adopting existing tools or OSS), state trade-offs in concrete numbers, and record the chosen approach as a durable Tech Spec paired with a MADR decision record.

```text
Light:          Resolve priors → Ask 3 framing Qs → 1 approach sketch → Write spec + decision*
Standard/Heavy: Resolve priors → Scoping brief → 2-4 distinct candidates → Pick → High-level design
                  → Critique* → Write spec + MADR decision record → Hand off to create-plan
                (*auto-skipped when absent/opted out)
```

## Sizing: Light vs Standard vs Heavy

Pick the smallest size matching risk (see [references/complexity-triage.md](references/complexity-triage.md)):

| Size | When to use | What changes |
|---|---|---|
| **Light** | Small reversible choice fitting in 2 sentences (or skip straight to `create-plan`) | Ask success metric, scariest failure, and done criteria directly; skip subagents and `critique`. |
| **Standard** | 2+ real architectural approaches with meaningful trade-offs | Scoping brief (Sets A & C), parallel evidence gathering, 2–4 candidates, offer `critique`. |
| **Heavy** | Cross-cutting, hard-to-reverse, or multi-service design | Full brief (Sets A, B, C), full candidate + OSS search, operability/risk, run `critique` unless opted out. |

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Decisions, not phases** | No phase lists, code, SQL, or function signatures—hand phasing off to `create-plan`. |
| **Decision record required** | Write `research/YYYY-MM-DD-techspec-<slug>.md` and `research/decisions/YYYY-MM-DD-<slug>.md` together, linked both ways (`decision: <id>` and `source: <spec path>`). |
| **Accepted decisions settled** | A candidate contradicting an accepted record names *"supersedes `<id>`"* in its trade-offs. Never contradict silently. The same holds for a rule or context boundary in a design document. |
| **Numeric trade-offs** | Quantify latency, services added, rows migrated, weeks, and license—avoid vague `"more complex"`. |
| **Brief, then ask** | Summarize options with concrete trade-offs in prose first. Never use `"Approach A / B"` labels or yes/no prompts. |
| **Glossary & supersede** | Use `prefLabel`s (`hiddenLabel` only in code spans or Terms rows). On supersede: set old spec `status: superseded` + `superseded_by:` + note under title, and old decision `status: superseded` only. On amend: set `amends:` on the new spec only. |
| **Unconfirmed runs** | Leave spec `draft` and decision `proposed` (`decision-makers: [claude]`); defer superseding until a human confirms. |

## Step 1: Resolve the input and load priors

- **Do**: Follow [references/input-resolution.md](references/input-resolution.md). Check git branch/commit and prior folders (`research/`, `.jeff/`, `thoughts/shared/tickets`). Load ticket (local file or Linear), PR (`gh pr view <n> --json number,title,body,state,headRefName,files,labels`), matching research doc, glossary label table, decision frontmatter (plus relevant accepted bodies), design documents found with [references/design-docs.md](references/design-docs.md) (canvases, context map, story map), and prior `research/*techspec*.md` files. Skip missing files silently.
- **Gate**: Ask input if empty. If a prior spec covers this topic, ask **supersede** / **amend** / **new scope**.

## Step 2: Size the spec
- **Do**: Classify Light / Standard / Heavy with top 2–3 signals and turn cost.
- **Gate**: Confirm size (offer *skip to `create-plan`* when Light).

## Step 3: Scoping brief
- **Do**: Light asks 3 questions directly (success metric, scariest failure, definition of done). Standard/Heavy drafts from [references/framing-questions.md](references/framing-questions.md) (material only, ≤2 sentences/item, confidence `high`/`med`/`low`, unknowns marked `GAP`).
- **Gate**: Confirm *correct as drafted*, *answer gaps*, *fix drafts*, *reframe*, or *pause*. Never design against an unapproved frame.

## Step 4: Generate candidates
- **Do**: Light sketches 1 approach inline. Standard/Heavy gathers evidence per [references/candidate-generation.md](references/candidate-generation.md) (code + OSS search for known primitives; verify cited lines yourself) and synthesizes **2–4 genuinely distinct candidates** with effort, risks, reversibility, license/delta (for OSS), and any *"supersedes `<id>`"* flag.

## Step 5: Pick an approach
- **Gate**: Brief every candidate with numeric trade-offs; ask user to pick one, **Combine**, **Need more info**, or **More options**. (If user defers after one recommendation, set `chosen_by: claude`.)

## Step 6: High-level design
- **Do**: Spec only weeks-to-reverse choices (storage, public interfaces, consistency, tenancy, sync vs async). State goals as impact. Include scenario walkthrough (not Light), glossary-named components, data/interfaces/dependencies/rollout (1 line), Mermaid diagram if non-obvious, open questions (owner + forcing function), and operability (Heavy only). Flag new/hidden nouns for Terms rows per [references/records.md](references/records.md).

## Step 7: Critique
- **Do**: Skip on Light; ask on Standard; run on Heavy unless opted out. Pass the draft to `critique` per [references/critique-integration.md](references/critique-integration.md) and group findings into **Blockers / Material / Polish**.
- **Gate**: Ask *address all* / *blockers only* / *write as-is* / *re-pick approach*. Escalate to user if blockers persist after a second pass.

## Step 8: Write the spec and decision record
- **Do**: Follow [references/records.md](references/records.md). Fix paths (`research/YYYY-MM-DD-techspec-<slug>.md`, `research/decisions/YYYY-MM-DD-<slug>.md` or `.jeff/decisions/`). Write spec via `write-artifact` (`template: generic`, [templates/tech-spec-template.md](templates/tech-spec-template.md)) and decision (`template: decision`, `source:`, `affects:`, optional `supersedes:`). Never leave a spec pointing at a missing decision ID (`decision: null` if decision write fails twice). Apply supersede/amend edits only after writes succeed.
- **Artifact**: Paired Tech Spec + MADR decision record.

## Step 9: Handoff and Linear sync
- Share spec path, decision ID, chosen approach, top 2 trade-offs, and critique result. Offer `create-plan <spec>`, revise, or stop (plus `ubiquitous-language` for non-`none` Terms rows).
- When `ticket_id` is set (unless opted out), invoke `linear-ticket-status-sync` (`<TICKET> tech-spec`) and set `linear_synced:` to today's date (or `"skipped: <reason>"`).

## Troubleshooting
- **Framing changes mid-spec**: Restart Step 3 instead of patching old candidates.
- **Glossary disagrees with research doc**: Glossary wins; mark stale rows `reconcile`.
- **Linear fetch fails**: Ask the user to paste the ticket and retain `ticket_id` for Step 9.
