---
name: iterate-plan
description: >-
  Revises an existing implementation plan file based on feedback, review notes,
  or new findings while preserving phase structure, completed checkboxes, and
  vertical slicing. Verifies requested changes against live code and prior DDD
  or decision records before editing. Use when an existing plan needs updates
  (e.g. "update this plan", "revise Phase 2 of plans/...", "iterate on the
  plan from feedback"). Do not use for creating a brand-new plan (use
  create-plan), verifying finished code against a plan (use validate-plan), or
  executing a plan (use implement-plan).
compatibility: Uses git; optional subagent support for targeted follow-up research.
metadata:
  category: planning
  arguments: "[plan-file-path] [feedback]"
---

# Iterate Plan

Revise an existing implementation plan in place from feedback or new findings while keeping it grounded in live code, vertically sliced, and faithful to settled decisions.

```text
Read full plan → Verify changed areas in code/priors → Confirm edits → Update plan in place → Summarize
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Verify in code first** | Inspect affected code paths before editing—never assume a revision fits cleanly. |
| **Preserve vertical slicing** | Keep added/split phases delivering end-to-end capabilities (never split into layer-only `data model` vs `API`). |
| **Preserve plan shape** | Keep metadata, `## Phase N:` headings, Automated/Manual splits, and completed `- [x]` checkboxes intact. |
| **Respect accepted decisions** | Flag any conflict with an accepted record in `research/decisions/` and ask before altering. |

## Workflow

### 1. Read plan & feedback
- **Do**: Check git context and any `research/ddd/` artifacts. Read the full plan file and identify which phases, scope lines, or commands change.
- **Gate**: Ask for the plan path (listing recent `plans/`) if missing, or requested revisions if no feedback was given.

### 2. Targeted research (only what changed)
- **Do**: Inspect implicated code paths, `research/ddd/` canvases, and `research/decisions/` records (in parallel if supported). Read newly implicated files in full.

### 3. Confirm, edit in place & summarize
- **Gate**: Summarize planned changes (affected phases, scope shifts, decision conflicts, verification updates) and confirm before rewriting.
- **Artifact**: Updated plan written back to the same path, followed by a concise bullet summary of changes.
