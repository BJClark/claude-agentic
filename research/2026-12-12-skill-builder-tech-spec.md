---
date: 2026-12-12
kind: research
topic: "Skill research: tech-spec (improve mode)"
status: shipped
---

# Skill Research: tech-spec

## Use Cases
1. Design step for a ticket after research: "tech spec for ENG-2310", "spec this out before we plan", "/tech-spec ENG-2310". Finds the ticket's research doc (`research/*-eng-2310-*.md`), loads the glossary and decisions, compares 2–4 approaches, writes `research/YYYY-MM-DD-techspec-<slug>.md` plus a MADR decision record for the chosen approach, and syncs Linear.
2. Replacing an earlier spec: "rework the approval flow; the 12-01 spec is wrong now". Supersedes the old spec *and* its decision (new decision `supersedes: [old id]`, old one `status: superseded`), and checks candidates against accepted decisions.
3. Edge: free-form topic in a repo with no glossary, ticket, or research. Still writes the decision record; new nouns go in "Terms introduced/changed" as proposed; `/ubiquitous-language` offered to start a glossary; nothing under `research/glossary/` is created.

## Category / Framing / Cadence / Orchestration
Document & Asset Creation · problem-first · one-shot · side-quests + fan-out (scoping draft and candidate workers delegated; input resolution inline)

## Orchestration Map
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
| 2 Scoping draft (Standard/Heavy) | Agent | general-purpose | sonnet | brief in framing-questions.md shape: answer, confidence, GAP | 1 |
| 4 Analogous code | Agent | researcher (code-investigation) | sonnet | 2–5 patterns with file:line | 1 |
| 4 Prior artifacts (Heavy) | Agent | researcher (artifact-research) | haiku | related specs/plans/DDD with decision ids | 1 |
| 4 OSS / prior art (Heavy; Standard on primitive match) | Agent | researcher (web-research) | sonnet | adopt/fork/build-inspired options with license, scale, delta | 1 |
| 4 Named pattern (conditional) | Agent | researcher (web-research) | haiku | 2–3 sources with tradeoffs | 1 |
- **Merge & verify**: main agent reads cited lines for any claim a candidate depends on, checks every candidate against accepted decisions it loaded in Step 1 (a candidate that contradicts one must say it supersedes it), and does glossary matching itself. Critique stays a `Skill` call (critique is `context: fork`). Team fallback: n/a.

## Baseline (old skill, sonnet executor, 3 runs, 13/34)
- B1 No decision record in any run; spec has no `decision:` frontmatter. In supersede, the old spec was marked superseded but its decision `2026-12-01-approval-flow-approach` stayed `accepted`, contradicting the accepted `2026-11-30-approval-state-on-purchase-request`. (all 3)
- B2 Never loads `research/glossary/` or `research/decisions/`. The ticket run found them only because the executor's input worker went looking; drift (Order, account, missing Reviewer) went to Open questions. No Terms section, no `/ubiquitous-language` handoff. (all 3)
- B3 Linear fetch named `mcp__linear__get_issue` (wrong server). (ticket-glossary)
- B4 Phantom agent types "input-resolver" and "scoping-brief"; executors substituted researcher. `Task`/`TodoWrite`, unguarded context commands, Ultrathink header, `Bash(git *)`/`Bash(gh *)`.
- B5 Stale cross-references: "Step 4 of the prior spec version", candidate-generation "Referenced from Step 3", critique "31 principles", framing 20 vs 25 questions, OSS search "ALWAYS RUN" vs size-gated, critique Mode B writes to `thoughts/shared/` while Guidelines forbid it, supersede/amend question only in Troubleshooting.
- B6 "write-artifact or direct Write": every run used direct Write, so spec frontmatter has no git_commit/branch.
- Kept (non-discriminating): spec path pattern, research doc found by the ticket run, supersede of old spec file, Linear sync handoff call, size triage.

## Requirements
- **Trigger**: `/tech-spec [ticket | PR | research doc | topic]`; model-invoked on "tech spec for X", "design doc for Y", "compare approaches for Z", "which way should we build this".
- **Input resolution (inline)**: ticket → `mcp__claude_ai_Linear__get_issue` (fallback `thoughts/shared/tickets/<ID>.md`, then ask to paste); PR → `gh pr view`; research by `research/*-<ticket lowercased>-*.md`; seeds = research doc's Summary / Open Questions / Terminology observed (no "Proposed approaches" section exists).
- **Step 1 priors**: glossary (`research/glossary/index.yml` → schemes, else `.jeff/glossary/`), decisions frontmatter (`research/decisions/`, else `.jeff/decisions/`), accepted decisions touching the area read in full; prior specs `research/*techspec*.md` + their `decision:`.
- **Output**: spec via write-artifact (`template: generic`, `kind: tech-spec`) at `research/{{date}}-techspec-<slug>.md`; decision via write-artifact `template: decision` at `research/decisions/{{date}}-<slug>.md` with Considered Options = candidates, `source` = spec path, `status` proposed|accepted matching spec draft|approved, `affects` = concept ids, `supersedes` = old decision id; then spec `decision:` set to that id. Old decision: only `status:` → superseded. "Terms introduced/changed" section; offer `/ubiquitous-language` with drift rows.
- **Tools**: Read, Grep, Glob, Edit, Agent, AskUserQuestion, Skill, Bash(git branch/log/status), Bash(gh pr view), Bash(ls), `mcp__claude_ai_Linear__get_issue`, `mcp__claude_ai_Linear__list_comments`.
- **Decision points**: size, scoping confirm, prior-spec supersede/amend (moved into Step 1), approach pick, sub-decisions, critique, handoff + Linear sync, glossary handoff (folded into handoff question).
- **Fragile**: write order (spec path fixed → decision → spec `decision:`), write-artifact args, supersede edits, Linear tool names. **Judgment**: candidate generation, penalty-for-being-wrong scoping, which nouns are domain terms.

## Evals
- ticket-glossary (billing-ticket, `/tech-spec ENG-2310`): spec + decision linked both ways, status match, ≥2 Considered Options, Gate 1, Terms section, UL handoff, no hidden labels, `affects` billing ids, research_doc found, Linear sync, `mcp__claude_ai_Linear__get_issue`. (12)
- supersede (billing-supersede): common + new decision supersedes old id, old decision superseded with reasoning intact, old spec superseded_by, cites 2026-11-30 decision. (13)
- bare (billing-bare, free-form): common + no glossary created, terms marked proposed. (9)
- Trigger queries: 10 should / 10 near-miss (research-codebase, create-plan, critique, grill-me, ubiquitous-language, improve-issue, debug-issue, improve-codebase-architecture, iterate-plan, write-artifact).

## Similar Skills
- grill-me / improve-codebase-architecture / research-codebase: priors load order, drift row `term → id|new in <scheme> — action — meaning`, write-artifact decision args, "Error: → fix and retry once", guarded context, narrow allowed-tools.
- critique: `context: fork`, accepts prose (advise-on-approach) — pass the draft inline, no temp file.
- linear-ticket-status-sync: has no `tech-spec` stage; its `research/*.md` auto-detect would misread a techspec file as research.
- create-plan: reads nothing specific from a spec yet (next Phase 4 item).

## Results
- **Output evals (sonnet executor, simulated answers = recommended, Standard size)**: new 34/34 vs old 13/34 (ticket-glossary 12/12 vs 5/12, supersede 13/13 vs 5/13, bare 9/9 vs 3/9).
- **Discriminating**: decision record linked both ways with status matching the spec, Considered Options = candidates, `affects` with billing ids, Terms introduced/changed section, `/ubiquitous-language` handoff, supersede of the old *decision* (old one `superseded`, reasoning untouched), no wrong Linear tool name. Non-discriminating: spec path, research doc found, old spec superseded, 11-30 decision cited, no glossary created, hidden-label check (the old-skill executors also avoided "order"/"account").
- **Grader changes after seeing results** (applied to both configs): Linear fetch passes when the local ticket file was used and no `mcp__linear__` name appears; bare terms accept the `propose concept` action; capital "Order" (fulfillment prefLabel) isn't a hidden-label hit. records.md's `propose concept` row was reworded at the same time (no re-run).
- **Triggers** (`claude -p`, skill installed, 20 queries): old 10/10 should, 0/10 false; new 10/10, 0/10.
- **Overhead**: new runs averaged 471 s and 115k tokens vs 531 s (±300 s, old executors polled background agents) and 126k.
- **Also changed**: linear-ticket-status-sync gains a `tech-spec` stage (auto-detect `research/*-techspec-*.md` before research, `## Tech Spec:` comment, target Ready for Plan).
- **Post-eval tweak** (not re-run): Step 9 sets `linear_synced` after a successful sync.
- **Open from executor notes (not addressed)**: a spec that supersedes a prior one auto-sizes Heavy; the skill has no slot for "code already violates an accepted decision" (both runs put it in Problem / Open questions); two accepted decisions already in conflict (fixture 11-30 vs 12-01) is handled only by superseding the one the old spec names.
