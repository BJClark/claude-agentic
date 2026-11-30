---
date: 2026-11-29
kind: research
status: approved
plan: plans/2026-11-29-ontology-lifecycle.md
---

# Skill Research: write-artifact (improve mode)

## Use Cases
1. **Record a decision.** A caller skill (ubiquitous-language, tech-spec, create-plan, grill-me) passes `template: decision` and `path: research/decisions/{{date}}-<slug>.md`. write-artifact writes a MADR 4.0 record whose `id` is the file name, runs Gate 1, and returns `Wrote N bytes to <path> (Gate 1 passed)` or `Error: Gate 1: …`.
2. **Existing writes unchanged.** `template: research` (build-trmnl-plugin, replatform-hanami) and the generic default (replatform-hanami) produce the same files as before.
3. **Refuse loudly.** Missing status, an id that doesn't match the file name, missing MADR sections, a decision path outside a `decisions/` folder, or an unknown template (including the dropped `glossary-scheme`) returns `Error:` and leaves nothing on disk.

## Category / Framing / Cadence / Orchestration
Document & Asset Creation · problem-first · one-shot · single (it is itself a `context: fork` subagent)

## Baseline (current HEAD version, snapshot at ~/.cache/skill-evals/write-artifact-workspace/skill-snapshot/)
- **No decision template.** `template: decision` returns `Error: unknown template 'decision'` (sonnet subagent run against the snapshot).
- **Silent invalid writes.** With the generic template, a decision record missing `status` and both MADR sections was written and reported as `Wrote 395 bytes …`; Gate 1 fails it three ways (sonnet subagent run, then `ontology-check`).
- **Callers can't wait for the result.** `context: fork` runs in the background by default (skill-builder `frontmatter.md`), yet api.md tells callers to check the `Error:` line before proceeding.
- **The "chokepoint" is a myth.** Only 3 call sites invoke write-artifact (build-trmnl-plugin:86, replatform-hanami:49,67); the 12 skills in its "Used by" table write directly. Gate 1 here covers only decisions written through it, so decision-emitting skills must call it.
- **Stale numbering.** `templates/ddd-06-canvases.md` says `ddd_step: 7`; Define is Step 6.
- **Description** is imperative ("Write, save…"), not third person; "MUST" shouting in Args Format.

## Requirements
- **Trigger**: other skills via the Skill tool; model-invocable. **Input**: the args block (unchanged shape). **Output**: the file at `path`, plus a one-line return. **Tools**: Read, Write, Bash for git/mkdir/date/basename, the Gate 1 checker, and `rm -f` on decision paths only. **Decision points**: none (non-interactive fork).
- **Fragile steps** (precise): placeholder substitution order; `id` derivation from the file name; Gate 1 command and its exit codes; delete-on-failure; the exact return-line formats.
- **Judgment steps**: none beyond parsing.
- **Settled with the user (2026-11-29):** drop the `glossary-scheme` template (ubiquitous-language owns scheme YAML and edits it additively); on Gate 1 failure remove the file and return `Error:` with up to 3 problem lines; Simple scope (SKILL.md ~50–70 lines, detail in references/api.md).
- **Checker missing** (ubiquitous-language not installed): write the file and return `Wrote … (Gate 1 skipped: checker not found)`.

## Evals
- Output scenarios (graded inline against a scratch git repo):
  1. Valid decision: file at `research/decisions/2026-11-29-split-account.md`, frontmatter `id` equals the file stem though the caller omitted `id`, `kind: decision`, both MADR sections present, return line ends `(Gate 1 passed)`, and `ontology-check` exits 0.
  2. Decision missing `status`: return starts `Error: Gate 1:` and names `status`; no file remains at the path.
  3. Regression: `template: research` with topic/researcher/status/tags writes the same frontmatter keys and body as the snapshot does for the same args, and the return line has no Gate 1 suffix.
- Trigger queries (Simple: top 3 + 3 near-misses): should — "persist this decision record to research/decisions via write-artifact", "save the DDD alignment as research/ddd/01-alignment.md", "emit the research doc with the research template"; near-miss — "create a plan for ENG-123" (/create-plan), "update the glossary for billing" (/ubiquitous-language), "write the PR description for #42" (/describe-pr).

## Similar Skills
- critique: the only other `context: fork` skill; it has unguarded `!` injection (fix in its own run).
- ubiquitous-language: owns the ontology contract and the checker this skill calls; owns glossary scheme files.
- Follow-ups outside this skill: replatform-hanami writes literal `YYYY-MM-DD` in paths; the `research` template yields `TBD` for unprovided fields; ddd-align hand-rolls frontmatter without `kind:`.
