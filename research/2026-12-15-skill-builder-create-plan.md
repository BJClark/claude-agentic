---
date: 2026-12-15
kind: research
topic: "Skill research: create-plan (improve mode)"
status: shipped
---

# Skill Research: create-plan

Improve mode, Phase 4 of `plans/2026-11-29-ontology-lifecycle.md`: create-plan loads the glossary and decision records, inherits an approved tech spec's decision, adds a Decision ID column to Technical Decisions, and records durable choices as MADR decisions.

## Use Cases
1. **Plan from an approved spec**: "plan this ticket: ENG-2310", "the tech spec is approved, break it into phases". The spec's chosen approach and decision are settled; its open questions become the plan's questions.
2. **Plan from research only**: "make a plan for ENG-2310" with a research doc, glossary, and accepted decisions but no spec. Accepted decisions bind the plan; a choice that contradicts one is flagged and either kept or superseded.
3. **Bare request**: "create an implementation plan to persist purchase requests in SQLite" in a repo with no glossary or decisions. Durable choices (storage format, schema management) still become decision records; nothing is invented for a glossary.

## Category / Framing / Cadence / Orchestration
Document & Asset Creation · problem-first · one-shot · side-quests (Step 1 research workers; priors read inline)

## Orchestration Map
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
| 1 Research | parallel Agent calls, one message | scout | haiku | paths + line numbers | 1 |
| 1 Research | same message | researcher (code-investigation) | sonnet | current implementation + one full vertical path, file:line | 1 |
| 1 Research | same message, only when no spec/research doc covers it | researcher (artifact-research) | haiku | related research, plans, DDD artifacts | 1 |
| 2 Follow-up | Agent | researcher | sonnet | answers to the named question | 2 |
- **Merge & verify**: main agent reads every file the workers cite before stating a finding. Glossary, decisions, spec, and research doc are read inline, never delegated, because they decide what's settled.

## Baseline (old skill, sonnet executor, 3 fixtures)
- B1 No decision records in any run, though each settled 3–7 durable choices (distinct Reviewers, the $10,000 boundary, `lines` as a JSON column, `PRAGMA user_version` migrations). Observed in all three plans' Technical Decisions tables.
- B2 No Decision ID column; prior decisions cited in prose by date only ("accepted decision 2026-11-30").
- B3 With an approved spec, Step 2 re-asked the approach the spec had chosen; the spec's open questions had no step and were handled ad hoc.
- B4 Plan path split (`thoughts/shared/plans/` twice, `plans/` once); no frontmatter, so no ticket, kind, or link to the spec.
- B5 Glossary and decisions reached the plan only because the executor gave its artifact researcher a broad brief; the skill names neither. New nouns (Reviewer, Approval status) were never offered to `/ubiquitous-language`.
- B6 Template verification boilerplate (`make migrate`, `make typecheck`, `make lint`) doesn't exist in these repos; runs had to drop it by judgment.
- B7 Step 7 ("automatically invoke sync") contradicts Guideline 7 ("Linear sync is separate").
- B8 Code contradicting an accepted decision (`ApprovalService` vs 2026-11-30-approval-state-on-purchase-request) had no rule; the runs treated it as an Approach question.
- Hidden labels: none used in baseline bodies, so the prefLabel check is a regression guard, not a discriminator.
- Triggers (installed old skill): 10/10 should, 0/10 near-miss.

## Requirements
- **Trigger**: unchanged phrases plus "turn the tech spec into a plan"; keep 10/10, 0/10.
- **Input**: ticket id, tech spec path, research doc path, or free text.
- **Output**: `plans/YYYY-MM-DD-<ticket>-<slug>.md` (or `thoughts/shared/plans/` if the repo already uses it) via write-artifact `plan` template with `tech_spec`, `research_doc`, `decisions`; decision records in `research/decisions/` via write-artifact `decision`, `source` = plan path, Gate 1.
- **Tools**: Read, Grep, Glob, Edit, Agent, AskUserQuestion, Skill, guarded git context commands, `mcp__claude_ai_Linear__get_issue`, `mcp__claude_ai_Linear__list_comments`.
- **Decision points**: approach (only when no spec settles it), each costly decision, contradiction with an accepted decision (keep or supersede), outline, durable rows to record (multi-select), draft review, glossary handoff.
- **Fragile steps**: write-artifact args, decision ids, supersede edits (status line only), Decision ID cells resolving to files.
- **Judgment steps**: durable vs plan-local (outlives this plan / constrains later code or plans → durable), slicing, which decisions are costly.
- Plan sections are a **Terms introduced/changed** section in tech-spec's row format; downstream contracts (`Phase N` headings, Automated Verification, `- [ ]`) stay unchanged.

## Evals
- spec-glossary (billing-spec: approved spec + accepted decision + glossary + BDD harness): plan path + frontmatter; Decision ID column; spec's decision id cited; approach not re-asked; durable rows recorded with source = plan path, Gate 1 passes; no supersede of the spec's decision; Terms section; prefLabels; Phase 0; Linear sync with `create-plan`.
- glossary-nospec (billing-ticket: research doc + glossary + decisions, no spec): accepted 2026-11-30 decision cited by full id in the table; durable records written; Terms section; prefLabels; Linear sync.
- bare (billing-bare, SQLite persistence): plan written; Decision ID column; at least one durable record (storage/schema) with Gate 1 passing, no `affects`; no glossary files created; Terms rows `new in …`; no `make` boilerplate.
- Trigger queries: 10 should / 10 near-miss (tech-spec, iterate-plan, implement-plan, validate-plan, ddd-plan, grill-me, research-codebase, sprint planning, qrspi, write-artifact).

## Similar Skills
- tech-spec: priors loading in Step 1, write-artifact args, superseding, Terms rows — borrow verbatim formats.
- grill-me: confirm-then-record multi-select for durable choices at handoff.
- ddd-plan: also writes `plans/`; create-plan stays the ticket/feature planner.
- iterate-plan, implement-plan, validate-plan, linear-ticket-status-sync: read phases, Automated Verification, checkboxes, ticket id; none read frontmatter or the decisions table.

## Results
- **Output evals (sonnet executor, simulated answers = recommended)**: new 41/41 vs old 17/41 (spec-glossary 16/16 vs 7/16, glossary-nospec 14/14 vs 6/14, bare 11/11 vs 4/11).
- **Discriminating**: plan frontmatter via write-artifact `plan`; Decision ID column with resolvable ids (spec decision and 2026-11-30 by full id); 3 new accepted records per run, `source` = plan path, ids in the table, Gate 1 passing; Terms introduced/changed section; approach not re-asked when an approved spec settled it. Non-discriminating: plan path, downstream shape (Phase N, Automated Verification, checkboxes), no `make` boilerplate, prefLabels, Linear sync request, Phase 0, spec decision not superseded, no glossary invented.
- **Grader**: written before the new runs, unchanged after.
- **Triggers** (`claude -p`, installed, 20 queries): old 10/10 should, 0/10 false; new 10/10, 0/10.
- **Overhead**: new 296 s and 107k tokens per run vs old 236 s and 119k.
- **Post-eval tweaks** (not re-run): plan path without a ticket (`plans/<date>-<slug>.md`); "missing method" counts as failing for the right reason; with no glossary every Terms row is `propose concept` (one bare run wrote `add hiddenLabel`).
- **Open from executor notes (not addressed)**: a spec's stale Terms rows are silently re-matched with no note of the drift; a harness that excludes `@wip` by default (`addopts = -m 'not wip'`) has no guidance for gating new scenarios; the fixture's pytest-bdd feature path is broken (both configs found it).
