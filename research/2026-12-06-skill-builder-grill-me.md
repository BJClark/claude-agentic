---
date: 2026-12-06
kind: research
status: shipped
plan: plans/2026-11-29-ontology-lifecycle.md
---

# Skill Research: grill-me (improve mode)

## Use Cases
1. **Standalone grill of a draft**: "/grill-me research/2026-12-01-approval-flow-techspec.md", "grill this spec", "poke holes in my plan", "stress-test the approval design before I plan it". Walks the undecided branches one at a time, with a recommendation each, closes what the code, canvases, glossary or prior decisions already settle, appends `## Grill Outcomes (YYYY-MM-DD)` to the artifact, records the user-selected durable choices as decision records, and hands vocabulary drift to `/ubiquitous-language` as concept-id rows.
2. **Orchestrated grill**: `Skill(skill: "grill-me", args: ...)` from `improve-codebase-architecture:134` (the only caller today). Returns the findings block (Resolved / Deferred / New open questions / Vocabulary drift / Strategic conflicts, plus Decision candidates) and writes nothing.
3. **Anti-patterns to avoid**: relitigating a choice an accepted decision record already made; editing glossary YAML directly (the hub owns accepted terms); grilling an empty ticket (redirect to `/improve-issue`).

## Category / Framing / Cadence / Orchestration
Research & Analysis · problem-first · turn-based iterative · side-quest subagent (one Explore worker builds the decision tree)

## Orchestration Map
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
| 2. Build the decision tree | `Agent` | Explore | haiku | JSON list of decisions (id, parent, question, settled_by, evidence, recommended, alternatives) | 1 per grill |
- **Merge & verify**: dedupe against the artifact's own open questions (keep the artifact's wording); spot-read every cited `settled_by` file:line before closing an item on it; recount after merging.
- **Team fallback**: n/a.

## Baseline (HEAD snapshot, `~/.cache/skill-evals/grill-me-workspace/skill-snapshot/`)
Two opus runs on a fixture tech spec that reuses the glossary's hidden labels (`order`, `account`), reopens an accepted decision (separate Approval Service vs `2026-11-30-approval-state-on-purchase-request`), and lists three open questions. Repo A has `research/glossary/` + `research/decisions/` + a Billing canvas + the generated index; repo B has only `.jeff/glossary/` + `.jeff/decisions/`. Simulated answers = recommended option.
- **G1 Stale paths, saved only by judgment.** Step 1b names `research/ubiquitous-language.md` as the glossary and never mentions `research/glossary/*.yml`, `research/decisions/`, or `.jeff/glossary/`. Run B: "Read literally, Step 1b says 'No priors found'." Both runs read the YAML and decisions anyway; the decision record was the strongest evidence in both.
- **G2 No decision records.** 12–14 durable choices per run (approval state on the aggregate, rejected is terminal, expiry, two-Reviewer rule, threshold semantics) went only into the appended Grill Outcomes.
- **G3 Free-form glossary handoff.** A table mixing "already a hiddenLabel, no action" rows with new concepts, no scheme or concept id per row, no proposed/accepted split.
- **G4 Question load and procedure.** 13 and 14 questions. The ">15 items" rule doesn't say whether file-settled items count; no merge rule for duplicates between the artifact's open questions and the tree; the subagent's count was wrong and nothing told the skill to check it.
- **G5 Static.** "Recent drafts" `ls -t research/*.md plans/*.md` fails under zsh when `plans/` is missing; Ultrathink header; `Task`/`TodoWrite`; unguarded `git` injection at :20-21; standalone vs orchestrated detection unstated; Guideline 7 claims `/tech-spec` and `/create-plan` call it (they don't); the handoff has `stop` instead of the `defer` option its own rule requires.
- **Callers (researcher sweep).** Only `improve-codebase-architecture/SKILL.md:134` (orchestrated, no output path), which parses Resolved / Deferred / New only (:134, :166). Headings must stay stable.

## Requirements
- **Trigger**: `/grill-me [artifact-path | ticket | PR | topic]`, model-invoked on "grill / stress-test / poke holes". **Input**: as today. **Output**: `## Grill Outcomes (YYYY-MM-DD)` appended to the artifact (or `research/YYYY-MM-DD-grill-<slug>.md`), decision records at `research/decisions/YYYY-MM-DD-<slug>.md` (or `.jeff/decisions/` when that is the only decisions folder) via write-artifact `template: decision`, and a `/ubiquitous-language` handoff. **Tools**: Read, Grep, Glob, Agent, AskUserQuestion, Skill, Edit, Write, Bash(git/gh/ls).
- **Decision points**: every unsettled branch (Brief-then-Ask with a `defer` option); tree size > 15 askable items (grill all / top-N / subtree); handoff (persist target, which resolved items become decision records as a multi-select, glossary handoff).
- **Fragile steps**: prior paths and the load order; decision emission args (`template`, `path`, `title`, `status`, `affects`, `source`); Grill Outcomes and findings-block headings (a caller parses them); never editing glossary YAML or an existing decision's reasoning.
- **Judgment steps**: which branches are load-bearing; the recommended answer; whether a prior decision really settles a branch or only touches it; which resolved items pass the three-prong test.
- **Settled with the user (2026-12-06)**: the user picks decision records at handoff from items pre-recommended by the three-prong test (hard to reverse, surprising without context, real trade-off); the model moves to `sonnet` (every answer is human-gated); Medium scope (~150 lines, formats in a reference).

## Evals
- Output scenarios (simulated answers = recommended option):
  1. **research-repo** (repo A, standalone): the Approval Service branch is closed by citing `2026-11-30-approval-state-on-purchase-request` (not asked as an open choice); drift `order` → `billing/purchase-request` and `account` → `billing/customer` cited by concept id; ≥1 new decision record whose `source` is the spec path and Gate 1 passes; Grill Outcomes cite the new decision ids; `research/glossary/*.yml` unchanged; handoff rows carry concept ids or a target scheme.
  2. **jeff-fallback** (repo B, standalone): priors loaded from `.jeff/glossary/` + `.jeff/decisions/` (no "no priors found"); the accepted decision is cited; new records land in `.jeff/decisions/` and pass Gate 1; no `research/glossary/` created.
  3. **orchestrated** (repo A, called with an in-memory brief as improve-codebase-architecture does): returns the findings block with Resolved / Deferred / New open questions headings and a Decision candidates list; `git status` clean.
- Trigger queries: ~20 (10 should / 10 near-miss: critique, tech-spec, create-plan, iterate-plan, improve-issue, ubiquitous-language).
- Models: sonnet (target) on all three; haiku on research-repo as the cheaper check.

## Similar Skills
- critique: checklist review against principles, not a decision tree; never prescribes. Near-miss "is this idiomatic?"
- tech-spec: produces "Open questions" and "Alternatives considered" that grill-me reuses verbatim; owns approach decisions (Phase 4 adds its own decision emission).
- create-plan / iterate-plan: write and revise plans; grill-me hardens drafts before them.
- ubiquitous-language: receives grill-me's drift rows; owns accepted terms and naming decisions.
- improve-codebase-architecture: the only orchestrated caller; parses Resolved / Deferred / New.

## Results
- **Output evals (sonnet, simulated answers = recommended)**: iteration 1 new 16/17 vs old 13/17; iteration 2 new 17/17 (research-repo 7/7, jeff-fallback 5/5, orchestrated 5/5); orchestrated recheck after final wording 5/5. Haiku executor on research-repo: 7/7.
- **Discriminating assertions**: decision records with `source` + Gate 1, outcomes citing record ids, `.jeff/decisions/` placement, Decision candidates in the findings block. Non-discriminating (both pass): decision cited, drift by concept id, glossary untouched; the old skill reaches these through the generated index table and its Recent decisions links.
- **Triggers** (`claude -p`, 20 queries): old description 8/10 should, 0/10 near-miss false; new 9/10, 0/10. The one miss ("grill me on the approach in chat above") has no chat in `-p`.
- **Overhead**: about +170 s and +12% tokens per run, mostly the haiku tree worker and writing records. Every run saw the worker over-claim `settled_by`; the spot-read step caught each.
- **Iteration 2 fixes**: a contradiction of an accepted decision is one keep/supersede/defer question (children close with it); a word already hidden under a concept is cited, not asked; the orchestrated block keeps every heading; Amendments list instead of editing the artifact body; dangling prior citations settle nothing.
- **Found along the way**: `ontology-check` exited 0 on a path that doesn't exist (a false "Gate 1 passed" when run from the wrong directory); it now exits 2, which write-artifact reports as skipped. Fixed in ubiquitous-language with a regression test.
- **Install note**: grill-me was never installed in `~/.claude/skills/` before this run.
