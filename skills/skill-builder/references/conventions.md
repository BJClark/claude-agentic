# Skill Conventions Reference

House conventions for portable, human-readable skills in this repository. For frontmatter field semantics, see `frontmatter.md`.

## Contents

- Frontmatter shape
- Body structure
- Output path conventions
- Interactive decision pattern
- Sub-agent roles
- Anti-patterns

## Frontmatter shape

```yaml
---
name: create-plan
description: >-
  Creates a phased vertical-slice implementation plan for a ticket or feature.
  Use when ready to break a settled design into deliverable phases before coding.
  Do not use for comparing architectural approaches (use tech-spec).
compatibility: Uses git; optional Linear MCP for ticket lookup and sync.
metadata:
  category: planning
  arguments: "[ticket-id | tech-spec | description]"
---
```

## Body structure

Aim for 60–110 lines (strict max 500 lines) using the SOP/Playbook layout:
1. `# Title` + 1–2 sentence overview
2. 3-line ASCII flow diagram (`text` fenced block) showing Quick vs Full where applicable
3. Optional `## Sizing: Quick vs Full` table (auto-skip absent repo integrations)
4. `## Rules & Inline Contracts` table folding the 20% most-violated `references/` rules inline
5. Numbered workflow steps with **`Do` / `Gate` / `Artifact`** bullets (preserving any `software-factory` anchor headings checked by `scripts/evals/lint_skills.py`)
6. Concise `## Troubleshooting` (real failure modes only)

## Output path conventions

| Artifact type | Path |
|---|---|
| Plans | `plans/YYYY-MM-DD-<ticket>-<slug>.md` (or `thoughts/shared/plans/`) |
| Research docs | `research/YYYY-MM-DD-<topic>.md` |
| Tech specs | `research/YYYY-MM-DD-techspec-<slug>.md` |
| Decision records | `research/decisions/YYYY-MM-DD-<slug>.md` |
| Glossary schemes | `research/glossary/<scheme>.yml` (+ `research/ubiquitous-language.md` index) |
| DDD artifacts | `research/ddd/NN-name.md` |
| PM build plans | `research/pm/build-plan.md` |
| PR descriptions | `prs/{number}_description.md` |
| Critique reports | `thoughts/critique/<YYYY-MM-DD-HHMM>-<slug>.md` |
| Loop / orchestrator state | `thoughts/shared/<domain>/<skill>-<id>.md` |
| Eval datasets & runners | `evals/` and `scripts/evals/` (never inside `skills/`) |
| Live eval workspaces | `~/.cache/skill-evals/<skill>-workspace/` |

## Interactive decision pattern

Brief the user in 1–3 sentences with concrete evidence and trade-offs, then ask them to choose from specific options (recommended first). Avoid bare `"Should I proceed?"` yes/no prompts and never ask questions that can be answered directly by reading the repo.

## Sub-agent roles

See `references/ROLES.md` at the repo root for the full taxonomy:
- `scout`: locates files and line numbers only
- `researcher`: read-only investigation (`code-investigation`, `artifact-research`, `web-research`)
- `developer`: implements a single plan phase or scoped fix and returns a compact report
- `qa-engineer`: runs tests/verification against completed work
- `architect`: produces an alternative interface under a stated constraint

Always note a sequential fallback when a host lacks subagent support.

## Anti-patterns

- Imperative or vague descriptions missing `"Use when ..."` or `"Do not use for ..."` boundaries
- Vendor-specific frontmatter keys, shell injections, or host-only tool call syntax in `SKILL.md`
- Hardcoded personal workspace/user IDs inside shared skills
- Reference files over 100 lines with no table of contents, or chained reference-to-reference links
- Packing templates and deep domain specs directly into `SKILL.md`
- Shouted caps (`ALWAYS`/`NEVER`/`MUST`) without explaining why the rule matters
- Storing eval clutter inside `skills/` (where `scripts/install.sh` syncs with `rsync --delete`)
