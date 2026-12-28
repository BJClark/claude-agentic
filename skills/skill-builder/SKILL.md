---
name: skill-builder
description: >-
  Builds, audits, or refactors Agent Skills (SKILL.md plus optional references,
  templates, and scripts) through a Research, Plan, Implement, and Evaluate
  workflow aligned with the agentskills.io open standard: trigger-optimized
  descriptions with negative boundaries, progressive disclosure, baseline-backed
  output and trigger evals, multi-agent orchestration, and loop-safe design. Use
  when creating a new skill, fixing under- or over-triggering, or refactoring
  an existing SKILL.md (e.g. "build a skill", "audit skills/foo", "why isn't my
  skill triggering"). Do not use for writing application plans (use create-plan)
  or critiquing app code (use critique).
compatibility: Uses git; python3 for scripts/evals/ lint and eval runners.
metadata:
  category: meta
  arguments: "[skill-name | path/to/SKILL.md]"
  recommended-tier: high
---

# Skill Builder

Create or improve portable, human-readable Agent Skills using the SOP/Playbook format, strict `agentskills.io` frontmatter, and measurable evals.

```text
Phase 1: Research & baseline → Phase 2: Plan & frontmatter → Phase 3: Implement SOP + inline rules
  → Phase 4: Lint + trigger evals + output evals → Install / ship
```

## Rules & Inline Contracts

Sources of truth: `https://agentskills.io`, [references/frontmatter.md](references/frontmatter.md), [references/conventions.md](references/conventions.md), and [references/evals.md](references/evals.md). (Also read [references/loop-design.md](references/loop-design.md) for loops and [references/multi-agent.md](references/multi-agent.md) for fan-out/teams.)

| Rule | Exact Contract / Why |
|---|---|
| **Measure before writing** | Capture baseline gaps (or snapshot the existing skill to `~/.cache/skill-evals/<name>-workspace/skill-snapshot/` in improve mode) before editing. |
| **Strict portable frontmatter** | Only `name`, `description`, `license`, `compatibility`, `metadata`. Zero vendor-specific frontmatter keys or body syntax (no shell injection, host tokens, or host tool names). |
| **SOP + inline 20% rules** | Keep `SKILL.md` under 500 lines (target ~60–110) with a 3-line flow, compact `Rules & Inline Contracts` table (folding the 20% most-violated reference rules inline), Quick vs Full sizing where earned, and `Do / Gate / Artifact` steps. |
| **Factory anchors sacred** | Never rename any of the 7 `software-factory` anchor headings verified by `scripts/evals/lint_skills.py`. |
| **Eval files stay out of `skills/`** | Store datasets in `evals/`, runners in `scripts/evals/`, and temp runs in `~/.cache/skill-evals/<name>-workspace/` so `scripts/install.sh` never copies clutter. |

## Workflow

### 1. Research & baseline
- **Do**: Check git context and `skills/`. In improve mode, read the full skill and snapshot it first. Frame **category / scope / cadence / orchestration**, survey overlapping skills for negative-trigger boundaries, record concrete baseline gaps, and define ≥3 output scenarios (1 `boundary-stop`) + trigger queries.
- **Artifact**: `research/YYYY-MM-DD-skill-builder-<name>.md` (confirmed before planning).

### 2. Plan & design
- **Do**: Design minimal directory tree (`SKILL.md`, optional `references/`, `templates/`, `scripts/`), strict portable frontmatter (`name`, third-person `description` with `"Use when ..."` + `"Do not use for ..."`, ≤1,024 chars, no `<`/`>`, `compatibility`, flat `metadata`), and TOCs on any reference >100 lines.

### 3. Implement
- **Do**: Start from [templates/skill-template.md](templates/skill-template.md). Fold high-violation invariants inline; keep deep docs in `references/` (one level deep). For multi-agent skills add self-contained briefs + fallback; for loops add checkable stop condition, state file, whitelist, forbidden ops, and off-minute back-off.

### 4. Evaluate & ship
- **Gate**: Offer **Full eval suite** (recommended), **Quick inline**, or **Skip** (record reason in research doc).
- **Do**: Run `python3 scripts/evals/lint_skills.py`, `python3 scripts/evals/run_trigger_evals.py --mode offline --show-misses`, and `python3 scripts/evals/run_output_evals.py --validate`. For live LLM evals outside the sandbox, use `--mode claude` or `--export-skill-creator <name>`. Report file paths, line counts, metrics, and install command (`rsync -av --delete skills/<name>/ ~/.claude/skills/<name>/` or `bash scripts/install.sh`).
