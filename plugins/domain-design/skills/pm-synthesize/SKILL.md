---
name: pm-synthesize
description: >-
  Synthesizes a Jeff Patton story map (.jeff/*STORY_MAP*.md, supporting both
  jeff 0.4+ heading layouts and legacy table layouts) plus optional DDD and
  BDD artifacts into a machine-readable Linear build plan at
  research/pm/build-plan.md without performing Linear writes. Use when turning
  discovery artifacts into a structured initiative/project/milestone/issue plan
  (e.g. "synthesize the build plan", "turn our story map into build-plan.md").
  Do not use for running the outer PM orchestrator with Linear execution (use
  pm) or creating live Linear initiatives directly (use linear-pm).
metadata:
  category: pm
  arguments: "[story-map-path]"
  recommended-tier: high
---

# PM Synthesize: Artifacts to Build Plan

Transform a Jeff Patton story map and optional discovery/DDD artifacts into a machine-readable Linear build plan at `research/pm/build-plan.md`.

```text
Discover artifacts → Parse map layout (jeff 0.4+ or legacy) → Enrich (DDD/BDD/Opps)
  → Assign states → Review hierarchy gate → Write research/pm/build-plan.md
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Story map is backbone** | Optional DDD, BDD, and opportunity docs enrich issues—never invent stories absent from the map. |
| **No Linear writes** | Output `research/pm/build-plan.md` only; live creation belongs to `pm` / `linear` / `linear-pm`. |
| **Bounded descriptions** | 3–6 lines per issue linking artifact paths rather than copying full docs. |
| **Missing facts stay missing** | `Done when`, `Out of scope` and `Depends on` come from the artifacts; write `?` when they don't say. |
| **Conservative states** | `Backlog` (minimal) · `Todo` (activity context, no AC) · `Ready for Research` (both DDD enrichment AND BDD AC). |
| **No map = stop** | Never fabricate features if `.jeff/*STORY_MAP*.md` is missing. |

## Story Map Layout Support

Ignore placeholders and HTML comments; extract product name from `.jeff/config.yaml` (`project_name`) or `# Story Map: {name}`:
| Element | Headings layout (jeff 0.4+: `## Map` & `## Releases`) | Tables layout (legacy: `## Backbone` & `## Ribs`) |
|---|---|---|
| **Activities** | `###` under `## Map` (`####` = steps) | Column headers of `## Backbone` |
| **Walking skeleton** | IDs on R1's **Walking skeleton** line (`Release 1: Walking Skeleton`; activity-only milestones) | Rows of `## Walking Skeleton` (`Walking Skeleton (MVP)`; `{activity} MVP` milestones) |
| **Release N / Future** | Tagged `· RN` (minus skeleton) / `· Later` or untagged | Rows of `### Release N` / `### Future` |
| **Release goal** | **For / Outcome / Measure** under `### RN:` | Not recorded |

## Workflow

### 1. Discover & parse
- **Do**: Check git context. Read `.jeff/*STORY_MAP*.md` (stop and ask if missing), optional `.jeff/` (`OPPORTUNITIES.md`, `HYPOTHESES.md`, `TASKS.md`, `research/INSIGHTS.md`, `config.yaml`), and optional `research/ddd/` (`01`, `02`, `03`, `06`). Display **Artifact Discovery** table and parse layout above (keeping **Goes wrong / Why / Assumes** notes on jeff 0.4+).

### 2. Enrich & assign states
- **Do**: Add at most 1 bounded-context label (`03`), 1 domain event (`02`), and 1 aggregate ref (`06`) per story using `01` terms. Match `.jeff/TASKS.md` BDD criteria by `Source:` reference. Link opportunities/insights. Assign `Backlog` / `Todo` / `Ready for Research`.

### 3. Review & write `research/pm/build-plan.md`
- **Gate**: Present Initiative → Projects → Milestones → Issues hierarchy and confirm before writing.
- **Artifact**: Populate [templates/build-plan-template.md](templates/build-plan-template.md) (`mkdir -p research/pm/`) with frontmatter, Initiative, Labels, per-release Projects (Milestones + `# | Title | Description | Activity | State | Labels | Milestone | Linear ID` table), and Artifact Sources. Summarize counts by state.
