---
date: 2026-12-12
kind: research
topic: "Skill research: research-codebase (improve mode)"
status: shipped
---

# Skill Research: research-codebase

## Use Cases
1. Factual deep-dive before a change: "research how a Purchase Request gets from intake to approval", "document the billing subsystem", "map the code for X". Output: one research doc that also records the domain terms the code uses against the project glossary.
2. The research step for a ticket, alone or from `/qrspi`: "/research-codebase ENG-2310". Reads the ticket, notes the outside-in spec harness for `/create-plan`, syncs the ticket via `/linear-ticket-status-sync`.
3. Edge: a repo with no glossary. Terms are still listed (all proposed) and `/ubiquitous-language` is offered to start one; nothing under `research/glossary/` is created.

## Category / Framing / Cadence / Orchestration
Research & Analysis · problem-first · one-shot · fan-out (parallel read-only workers, cap 6)

## Orchestration Map
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
| Where | Agent | scout | haiku | paths + line numbers | 1 |
| How | Agent | researcher (code-investigation) | sonnet | data flow, callers, file:line | 1–2 |
| Specs harness | Agent | researcher (code-investigation) | haiku | harness fields from the template | 1 |
| Terms | Agent | Explore | haiku | rows: term, forms in code, file:line | 1 |
| Prior artifacts | Agent | researcher (artifact-research) | haiku | related docs, decision ids | 1 |
- **Merge & verify**: main agent reads cited lines for every claim it keeps, runs `git log` itself (workers have no shell), and does the glossary matching itself against the loaded labels (deterministic, not delegated). Team fallback: n/a (experimental team mode dropped).

## Baseline (old skill, sonnet, 3 runs)
- B1 No terminology section. With a glossary present, drift ("Order*" classes vs the hidden label "order") was scattered into Patterns / Historical Context; on bare code, nothing. (glossary-terms, bare-terms)
- B2 No `/ubiquitous-language` handoff in any run (handoff.md "none").
- B3 Output path differs by run (`research/` vs `thoughts/shared/research/`); template frontmatter hand-filled ("researcher: [Your name]", repository guessed). write-artifact's `research` template is "intended for research-codebase" but unused.
- B4 Stale frontmatter: `Task`, `TodoWrite` (unavailable to executors), four unguarded `!` commands, CRITICAL/DO NOT header, experimental team-mode section nobody reached.
- B5 Workers have no shell: `git log` and test counts fell to the main agent without the skill saying so; "run the baseline" can't happen without installing deps.
- B6 "Describe, don't evaluate" vs glossary/decision verdicts was unclear; runs hedged. Rule: report mismatches with the glossary or an accepted decision as facts, with ids, and no recommendation.
- Kept: harness detection was accurate (pytest-bdd, feature path, `-m 'not wip'`, CI job) and create-plan Step 3.5 depends on it.

## Requirements
- **Trigger**: `/research-codebase [question | ticket]`, model-invoked on "research how X works", "document Y", "map the code for Z", "research ENG-1234".
- **Input**: question, ticket id, or ticket file. **Output**: `research/YYYY-MM-DD-[ticket-]slug.md` via write-artifact (`template: research`), body from the skill's template with a **Terminology observed** section; offer `/ubiquitous-language` with drift rows; `/linear-ticket-status-sync <id> research-codebase` when a ticket was given.
- **Tools**: Read, Grep, Glob, Agent, AskUserQuestion, Skill, Bash(git branch/log/status, ls, gh repo view).
- **Decision points**: one closing question: glossary handoff (when drift rows exist) + follow-up research.
- **Fragile**: path and write-artifact args, drift row format, never editing glossary files. **Judgment**: which terms are domain terms (not framework words), meaning lines.

## Evals
- glossary-terms (billing-app): Terminology observed section; Order* → `billing/purchase-request` (hidden label) and `account_id` → `billing/customer` with file:line; an unglossed term (Reviewer/submitted/pending/hold) listed as proposed with a location; `/ubiquitous-language` offered with rows; glossary files untouched; doc under `research/` with write-artifact frontmatter.
- bare-terms (billing-app-bare): terms listed as proposed with locations; no `research/glossary/` created; `/ubiquitous-language` offered to start a glossary; no template placeholders left.
- ticket-specs (billing-app-specs, ENG-2310): spec surface names pytest-bdd, the feature file, and the `not wip` exclusion; `linear-ticket-status-sync ENG-2310 research-codebase` handoff; doc path `research/…eng-2310…md`; Terminology observed present.
- Trigger queries: 10 should / 10 near-miss (critique, debug-issue, improve-codebase-architecture, tech-spec, grill-me, ubiquitous-language, ddd-decompose, qa, create-plan, improve-issue).

## Similar Skills
- grill-me / improve-codebase-architecture: glossary load order (index.yml → schemes, `.jeff/glossary/` fallback) and the drift row format `term → id|new in <scheme> — none|add hiddenLabel|propose concept|reconcile — meaning`; handoff `Skill(skill: "ubiquitous-language", args: "<scheme> — drift from <source>: <rows>")`.
- ubiquitous-language contract ("How other skills hook in"): list candidates under "Terminology observed" with label, definition, source, code locations; never change accepted concepts.
- create-plan Step 3.5 reads the Executable Specification Surface; tech-spec finds prior research by `research/*-<ticket>*.md`; linear-ticket-status-sync globs `research/*.md`.

## Results
- **Output evals (sonnet, simulated answers = recommended)**: new 14/14 vs old 5/14 (glossary-terms 6/6 vs 1/6, bare-terms 4/4 vs 2/4, ticket-specs 4/4 vs 2/4).
- **Discriminating**: Terminology observed section with glossary matching (Order* → billing/purchase-request via hidden label, account_id → billing/customer, missing terms as propose concept), the /ubiquitous-language handoff with drift rows, write-artifact frontmatter, `research/` path with the ticket id. Non-discriminating: glossary untouched, spec-harness section, Linear sync handoff.
- **Triggers** (`claude -p`, skill installed, 20 queries): old 10/10 should, 0/10 false; new 10/10, 0/10.
- **Overhead**: about +22 s and -2k tokens per run.
- **Post-eval tweaks** (not re-run): one row per state field with its values; repo-relative paths from the terms worker.
- **Worker over-claim caught**: one run's Explore worker said a rejected decision had been applied; the Step 4 read fixed it.
