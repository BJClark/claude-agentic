---
name: create-plan
description: >-
  Creates a phased vertical-slice implementation plan for a ticket, approved tech
  spec, or feature, with automated and manual verification checkboxes, Phase 0
  failing BDD specs when a harness exists, and linked MADR decision records.
  Writes plans to plans/ through write-artifact using canonical glossary terms
  and syncs Linear status. Use when ready to break a settled design or ticket
  into deliverable phases before coding (e.g. "plan ENG-1234", "turn this tech
  spec into a plan", "create an implementation plan"). Do not use for comparing
  architectural approaches (use tech-spec), revising an existing plan (use
  iterate-plan), converting DDD canvases (use ddd-plan), or executing a plan
  (use implement-plan).
compatibility: Uses git; optional Linear MCP for ticket lookup and status sync.
metadata:
  category: planning
  arguments: "[ticket | tech-spec | research-doc | description]"
  recommended-tier: high
---

# Create Implementation Plan

Turn a settled design, tech spec, or ticket into a phased **vertical-slice** implementation plan where each phase ships a thin end-to-end capability a user or caller can exercise.

```text
Quick: Resolve input → Inspect path inline → Draft & write plan → Single review gate
Full:  Resolve priors → Parallel research → Settle costly choices → Phase 0 BDD*
         → Outline gate → Write plan + MADR records* → Approve & hand off*
       (*auto-skipped when absent in this repo)
```

## Sizing: Quick vs Full

Pick the smallest path that safely covers the work (auto-skip glossary, MADR, BDD, and Linear whenever absent in the repo):

| Path | When to use | What changes |
|---|---|---|
| **Quick** | Bug fix, small tweak, or 1–2 phases with no architectural ambiguity | Inspect code directly (no subagent fan-out), skip MADR records unless a durable rule changes, combine outline + plan approval into one gate. |
| **Full** | Multi-phase feature, approved tech spec, new data/API contract, or unclear seams | Run parallel read-only research, settle costly decisions, add Phase 0 BDD if harness exists, confirm outline before writing, persist durable MADR records. |

## Rules & Inline Contracts

These invariants come from [references/records.md](references/records.md) and [references/slicing-strategy.md](references/slicing-strategy.md):

| Rule | Exact Contract / Why |
|---|---|
| **Vertical slices** | Smoke test: *"If we shipped only this phase, what can a caller do that they couldn't before?"* Fold `"foundation"` layers into consumers, or mark horizontal with justification. |
| **Settled stays settled** | Approved tech specs and accepted records in `research/decisions/` (or `.jeff/decisions/`) are inputs, not questions. On conflict, name the ID and ask **keep** or **supersede**. |
| **Stable plan shape** | Use exact `## Phase N:` headings, real repo verification commands (never placeholders), and separate `- [ ]` **Automated** and **Manual** checkboxes (`implement-plan`, `validate-plan`, `iterate-plan` parse these). |
| **Decision ID column** | Every Technical Decisions row cites `<spec decision id>`, `<accepted/new record id>`, or `—` (plan-local only—never bare dates). New durable records write to `research/decisions/` (else `.jeff/decisions/`) with `source`, `affects`, and `supersedes`. |
| **Unconfirmed runs** | If no human confirms durable choices, still write records as `status: proposed` with `decision-makers: [claude]`, leave the plan `draft`, and skip superseding old records. |
| **Glossary read-only** | Use canonical `prefLabel`s (`hiddenLabel` only in code spans or Terms rows). Record new nouns as `- <term> → <concept id \| new in <scheme>> — <action> — <meaning> (<where>)`; never edit glossary files here. |
| **No open questions** | Research or ask before finalizing the plan. |

## Step 1: Resolve the input and load priors

- **Do**: Check git branch/commit and existing folders (`research/glossary`, `research/decisions`, `research/ddd`, `.jeff/`, `plans/`, `thoughts/shared/`). Read the ticket (`thoughts/shared/tickets/<ID>*.md` or Linear), matching non-superseded `research/*techspec*.md`, matching research doc, glossary label table, relevant accepted decisions, and the parts of the design documents in scope ([references/design-docs.md](references/design-docs.md)) directly (do not delegate). Each rule the change touches gets a test in the phase that touches it; what the story map puts in a later release stays out. Skip missing folders silently.
- **Gate**: Only if no input was given (ask what to plan) or the tech spec is `status: draft` (ask whether to plan from it or stop for `tech-spec`).

## Step 2: Choose size & research

- **Do**: State **Quick** or **Full** in one line.
  - **Quick**: Read the target files and test command inline.
  - **Full**: Run parallel read-only checks (scout file paths, trace one similar vertical end-to-end path + test/BDD commands, and check prior artifacts if no spec/research doc exists). Read every cited line yourself (max 2 follow-up searches).
- **Artifact**: Brief summary of what exists, what is **settled** (by full decision ID), code-vs-record contradictions, and remaining open questions.

## Step 3: Settle costly decisions (Full, or Quick if ambiguous)

- **Do**: Ask one focused question per expensive-to-reverse choice (data model, stored format, public API/event shape, domain rule/threshold, migration strategy, new dependency) with a recommendation and trade-offs. Skip hours-to-fix details. Ask **keep `<id>`** or **supersede `<id>`** on any contradiction with an accepted record.
- **Artifact**: Technical Decisions table (`Decision | Choice | Rationale | Decision ID`), tagging new rows **durable** or **plan-local**.

## Step 4: Plan phases (and Phase 0 BDD when applicable)

- **Do**: If Step 2 confirmed a BDD/outside-in harness (Cucumber, `pytest-bdd`, RSpec feature specs, Playwright, Behave, Capybara), add **Phase 0** writing failing acceptance specs first (distinguishing failing specs from already-passing **guards**) and fill the Executable Specifications table. Draft `Phase 1..N` as user-visible capabilities (walking skeleton first; patterns in [references/slicing-strategy.md](references/slicing-strategy.md)); put adjacent ideas in **What We're NOT Doing**.
- **Gate (Full only)**: Present the phase outline (titles + 1 line each) and ask: *outline looks right* / *re-slice* / *change scope*.

## Step 5: Write plan & decision records

- **Do**: Fix paths first: plan at `plans/{{date}}-<ticket-lowercased>-<slug>.md` (or `plans/{{date}}-<slug>.md`; use `thoughts/shared/plans/` if only that folder exists). Follow [references/records.md](references/records.md) §1–§2:
  - Write the plan via `write-artifact` (`template: plan`, `status: draft`, body from [templates/plan-template.md](templates/plan-template.md)).
  - In **Full** (or **Quick** with a durable rule change), bundle durable-record confirmation with review or write confirmed records (`template: decision`, `status: accepted`). On `Error:`, fix and retry once; on a second failure, set Decision ID to `—`, drop from `decisions:`, and notify the user.
  - Supersede old records (only after replacement writes succeed) by changing only their `status:` line to `superseded`.
- **Gate**: Present plan path, records written (if any), and assumptions. Ask: *approve* / *revise* / *re-slice* (plus which durable records to persist if not yet confirmed). On approve, update plan `status:` to `approved`.
- **Artifact**: Approved plan file (+ linked decision records when applicable).

## Step 6: Handoff

- If **Terms introduced/changed** has non-`none` rows ([references/records.md](references/records.md) §4), offer to pass them to `ubiquitous-language`.
- If a ticket ID is attached and Linear is configured (unless opted out), invoke `linear-ticket-status-sync` (`<TICKET> create-plan`).
- End with plan path, records written, and next step: `implement-plan <plan path>`.

## Troubleshooting

- **Tech spec approach looks wrong once code is read**: Do not re-pick here—explain why and offer `tech-spec` to supersede first.
- **No glossary exists**: Mark Terms rows `new in <expected scheme>` with `propose concept` and omit `affects` on records; never create glossary files.
- **`write-artifact` returns `Error:`**: Check unquoted `: ` in title, invalid `status`, or missing MADR headings; fix and resend once.
