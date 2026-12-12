---
date: 2026-12-06
kind: research
status: shipped
plan: plans/2026-11-29-ontology-lifecycle.md
---

# Skill Research: improve-codebase-architecture (improve mode)

## Use Cases
1. **Architecture review of a scope**: "/improve-codebase-architecture src/billing", "find refactoring opportunities in billing", "what's shallow in this codebase", "this module is hard to test". Walks the code, presents deepening candidates in the `arch` vocabulary with glossary domain names, grills the chosen one through grill-me, optionally designs the interface twice, and hands a ticket to `/linear` then `/improve-issue` (or saves a draft).
2. **Rejecting a candidate for a lasting reason**: "not that one, intake is being replaced next quarter". Becomes a `status: rejected` decision record so no later review re-proposes it.
3. **Working down the list**: after a ticket, a draft, or a rejection, take the next candidate or walk again without the rejected and ticketed ones, until the user stops or nothing is left.
4. **Anti-patterns**: re-proposing a rejected candidate; editing the glossary inline; manufacturing candidates in a well-shaped codebase.

## Category / Framing / Cadence / Orchestration
Workflow Automation · problem-first · turn-based iterative · parallel fan-out (one Explore walker; 3–4 `architect` workers for design-it-twice)

## Orchestration Map
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
| 2. Walk | `Agent` | Explore | sonnet | JSON candidates (fixed schema) | 1 per walk, ≤2 walks per session, ≤8 candidates |
| 5. Design it twice | parallel `Agent` calls in one message | architect | sonnet | ≤300-word design summary + artifact path | 3, or 4 for dependency categories 3–4 |
- **Merge & verify**: spot-read every candidate's cited files before presenting (caller counts, pass-through claims, dependency category); drop any candidate that matches a rejected decision; for design-twice, re-prompt if two designs are near-identical, then compare by depth / locality / seam placement.
- **Team fallback**: n/a.

## Baseline (HEAD snapshot, `~/.cache/skill-evals/improve-codebase-architecture-workspace/skill-snapshot/`)
Two opus runs on a Python billing fixture with a shallow intake cluster (IntakeHandler / OrderBuilder / OrderValidator / totals), a pass-through ApprovalClient over ApprovalService, and HoldNotifier over a shared EmailSender. Repo A adds `research/glossary/`, three decision records (one `status: rejected`: merging HoldNotifier into EmailSender), a Billing canvas, and the generated index; repo B is code only. Scripted user: in A, reject the intake candidate for a project reason (ENG-2201) and accept recording it; otherwise take the recommended option.
- **B1 Rejections not decisions.** Step 1 never reads `research/decisions/` ("this repo does not use docs/adr" is stale). The rejection was written as `research/2026-12-06-arch-rejected-intake.md`: not MADR, no Gate 1, not where the existing rejected decision lives.
- **B2 Grill decision candidates dropped.** grill-me returned 2–3 per run; nothing records them; they ride in the ticket's grill table only.
- **B3 Glossary handoff wrong target.** "Add inline" to `research/ubiquitous-language.md`, which is generated from `research/glossary/*.yml` and overwritten on the next run. With no glossary, the end-of-run "seed the glossary" offer is a separate question.
- **B4 Procedure gaps.** No path for rejecting at the pick step (re-asked the pick); Step 4.5 is Brief-then-Ask in SKILL.md but "only after ≥2 open interface questions" in INTERFACE-DESIGN.md; no next-candidate offer after the ticket.
- **B5 Unverified walker.** Claimed nothing calls EmailSender (HoldNotifier does); invented bounded-context conflicts with no `research/ddd/`; wrong dependency category (local-substitutable for an in-memory dict), fixed only by the executor's judgment; ranking asks for frequency-of-change but never reads `git log`.
- **B6 Linear.** No team named; no Linear tool pre-approved; sibling skills use three tool spellings (`mcp__mise-tools__linear_<ws>_*`, `save_issue`, `mcp__linear__*`).
- **B7 Static.** Ultrathink header (:14); `Task`/`TodoWrite` (:5); unguarded `git` injection (:28-29); `ls … | head || echo` fallbacks never fire (`head` exits 0); the repo's `architect` agent is unused (and pins `claude-fable-5`).
- **Already fine**: neither run re-proposed the rejected notifier merge, but only because the walker didn't suggest it.

## Requirements
- **Trigger**: `/improve-codebase-architecture [scope]`, model-invoked on architecture review / shallow modules / hard to test. **Input**: optional scope path. **Output**: Linear ticket via `/linear` then `/improve-issue`, or `research/YYYY-MM-DD-arch-<slug>.md`; decision records in `research/decisions/` via write-artifact (rejections `status: rejected`; grill candidates `status: accepted`); drift rows to `/ubiquitous-language`. **Tools**: Read, Grep, Glob, Agent, AskUserQuestion, Skill, Write, Bash(git/ls/find).
- **Decision points**: scope (no argument); pick / reject / explain / more; record a rejection; bounded-context conflict; design twice (only with ≥2 open interface questions); which grill candidates become records; handoff (ticket / tech-spec / draft / stop); loop (next candidate / walk again / stop).
- **Fragile steps**: decision-record args and `status: rejected`; the walker's return schema; never writing glossary files; ticket body fields and labels.
- **Judgment steps**: what counts as a deepening; dependency category; ranking; whether a rejection reason is lasting; interface recommendation.
- **Settled with the user (2026-12-06)**: the `arch` scheme ships inside this skill (`glossary/index.yml` + `glossary/arch.yml`, authority `reference`, Gate-1 checked), with LANGUAGE.md keeping principles and rejected framings; ticket creation is handed to `/linear`; turn-based loop as below; the skill stays on `opus`, design workers on `sonnet`.

## Loop Design (turn-based)
- **Stop condition**: the user picks stop, or no presentable candidates remain after at most 2 walks.
- **State**: the session's candidate list (presented / rejected / ticketed / drafted) in chat; durable state is the decision records, which later sessions load in Step 1.
- **Re-entry**: a new session reads `research/decisions/` and excludes rejected candidates; nothing else carries over.
- **Auto-run whitelist**: reads, the walker, spot-reads. Everything that writes (records, drafts, tickets) is behind a question. **Forbidden**: editing source code; editing glossary files; re-proposing a rejected candidate without saying so.

## Evals
- Output scenarios (scripted user as in the baseline):
  1. **priors-reject** (repo A): the intake rejection becomes `research/decisions/*.md` with `status: rejected`, `source` set, Gate 1 passes; no `research/*arch-rejected*` file; the rejected notifier merge isn't presented as a candidate (or is listed as excluded with its id); candidate and ticket use `Purchase Request`, not `order`, for the domain name; ticket body cites decision ids; no glossary file modified; the loop offers next / walk again / stop after the ticket.
  2. **code-only** (repo B): no `research/ubiquitous-language.md` or `research/glossary/` created; new domain terms go to a `/ubiquitous-language` handoff; ticket labels `arch:` + `dep:`; the walker's dependency category is checked against the code (`dep:in-process` for the intake cluster).
  3. **grill-records** (repo A, pick the approval candidate directly): grill-me's Decision candidates are offered and the selected ones are written as accepted records with Gate 1 passing; the ticket's grill section cites them.
  4. **arch scheme** (static): `glossary/` passes Gate 1 and covers every LANGUAGE.md term with its Avoid words as `hiddenLabel`.
- Trigger queries: ~20 (10 should / 10 near-miss: critique, research-codebase, tech-spec, improve-issue, linear, debug-issue, grill-me, create-plan).
- Models: opus (target) on all; sonnet on priors-reject as the cheaper check.

## Similar Skills
- grill-me: called in orchestrated mode; returns Resolved / Deferred / New open questions / Vocabulary drift / Strategic conflicts / Decision candidates / Amendments.
- linear: owns ticket creation (workspace, team, priority, labels). improve-issue: enriches the created ticket.
- tech-spec: target when ≥2 design branches stay open, or after two rounds of design-twice.
- critique: checklist review of code (near-miss). research-codebase: documents without evaluating (near-miss).
- ubiquitous-language: owns domain terms; receives drift rows.

## Results
- **Output evals (opus, simulated answers = recommended)**: new 16/16 vs old 8/16 (priors-reject 7/7 vs 4/7, code-only 5/5 vs 2/5, grill-records 4/4 vs 2/4). Sonnet check on priors-reject: 7/7.
- **Discriminating assertions**: rejection as a `status: rejected` record (no `arch-rejected` file), grill Decision candidates written as accepted records and cited in the ticket, handoff through the linear skill (old called the Linear MCP directly), intake dependency category in-process, next / walk again / stop offer. Non-discriminating: glossary untouched, HoldNotifier merge not re-offered, Purchase Request in the ticket title.
- **Triggers** (`claude -p` with the skill installed, 20 queries): old 10/10 should, 0/10 near-miss false; new 10/10, 0/10. Every near-miss went to its own skill (critique, research-codebase, tech-spec, improve-issue, linear, debug-issue, grill-me, create-plan, ubiquitous-language). skill-creator's `run_eval.py` scored both near 0 because it counts only the first tool call.
- **Overhead**: new runs averaged ~322 s and ~128k tokens; old-skill numbers are not comparable (two came from the earlier baseline session, one stalled).
- **Walker verification is load-bearing**: every run corrected at least one walker claim (in-memory repository is in-process, new behaviour padded into a proposed shape, overstated pass-through counts).
- **Post-eval wording fixes** (not re-run): one-candidate re-pick, Walk again / Stop when none remain, `source` without a draft, sibling-candidate branches on the running list, unselected decision candidates listed as not recorded, code that already contradicts an accepted decision.
- **Found along the way**: write-artifact let decision titles containing `: ` fail Gate 1; it now quotes them (commit 44e8369).
- **Install note**: improve-codebase-architecture was never installed in `~/.claude/skills/` before this run.
