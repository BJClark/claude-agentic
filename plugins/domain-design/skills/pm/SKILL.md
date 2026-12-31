---
name: pm
description: >-
  Orchestrates the end-to-end PM workspace build workflow from Jeff Patton
  story map and optional DDD artifacts through pm-synthesize into
  research/pm/build-plan.md, checking for resumable state and pausing at
  confirmation gates before any Linear ticket creation. Use when running or
  resuming the full PM workflow (e.g. "start the PM workflow", "resume /pm").
  Do not use when invoking build-plan synthesis directly without the outer
  orchestrator (use pm-synthesize) or managing live Linear initiatives (use
  linear-pm).
metadata:
  category: pm
  arguments: "[story-map-path]"
---

# PM Workspace Build Workflow

Run or resume the product-management workspace build pipeline inline so every gate reaches the user before any Linear mutations happen.

```text
Check .jeff/*STORY_MAP*.md + research/pm/build-plan.md → Resume/fresh gate
  → pm-synthesize → Review build-plan.md gate → Approve / Iterate / Stop
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Run inline** | Keep confirmation gates in the main session (never inside a non-interactive subagent). |
| **Gate before Linear writes** | Present `research/pm/build-plan.md` for explicit approval before creating any Linear issues. |
| **Resume cleanly** | Surface existing `research/pm/build-plan.md` status and ask before overwriting. |

## Workflow

### 1. Check existing artifacts
- **Do**: Search `.jeff/*STORY_MAP*.md` (required), `research/pm/build-plan.md`, and `research/ddd/0*.md`.
- **Gate**:
  - **Existing build plan**: Show status, issue count, and how many have Linear IDs; ask **resume** / **re-synthesize** / **review**.
  - **Story map only**: Summarize story map + DDD count; ask to proceed or stop.
  - **No story map**: Report missing `.jeff/*STORY_MAP*.md` and stop.

### 2. Synthesize & gate
- **Do**: Invoke `pm-synthesize` with story map path, resume flag, DDD paths, and user notes.
- **Gate**: Present `research/pm/build-plan.md` and ask: **approve** (proceed to Linear creation if configured), **iterate** (re-run `pm-synthesize` with feedback), or **stop here**.

### 3. Completion summary
- Report `research/pm/build-plan.md` and next steps (team review, `linear-pm` to create the project and tickets, or manual export).
