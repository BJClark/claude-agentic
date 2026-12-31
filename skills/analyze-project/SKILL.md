---
name: analyze-project
description: >-
  Audits every story in a Linear project for completeness and coverage gaps,
  appends improvements to incomplete stories, drafts missing stories, and moves
  cards forward-only to Ready for Research. Only run when explicitly requested
  by the user. Use for a whole-project story audit before engineering begins
  (e.g. "run analyze-project on Billing Rewrite"). Do not use for enriching a
  single ticket (use improve-issue) or managing initiatives/milestones (use
  linear-pm).
compatibility: Requires configured Linear MCP tools with project and issue access.
metadata:
  category: linear
  arguments: "[project-name | project-id]"
  invocation: manual
---

# Analyze Project

Audit a Linear project holistically from starting state to end state—spot gaps, improve incomplete stories in batches, create approved missing stories, and move eligible cards forward-only to **Ready for Research**.

```text
Resolve project + initiative/siblings → Confirm scope → Score stories & 5-dim gaps
  → Batched approval (~5/batch) → Append updates & advance forward-only → Summary table
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Require explicit project** | If no project name/ID was given, ask and wait—never touch any Linear tickets. |
| **Respect sibling scope** | Check parent initiative + sibling projects so you never propose work owned elsewhere. |
| **Append, never overwrite** | Preserve original story descriptions and append approved sections only. |
| **Batch approvals (~5)** | Group story edits for approval instead of interrupting one card at a time. |
| **Ask before starting work** | Moving a card to `Ready for Research` can start automated work, at once if it is delegated. Name the cards, say which are delegated, and wait for a yes. Leave blocked cards where they are: a blocking link does not hold them back. |
| **Forward-only status** | Skip stories already at/past `Ready for Research` and record why in the summary. |

## Workflow

### 1. Resolve project & load context
- **Do**: Check git context. Confirm workspace and load workflow state IDs from [../linear/references/ids.md](../linear/references/ids.md). Fetch target project, parent initiative, sibling projects, and all project issues with full details. Present **Project Context** summary.

### 2. Confirm scope (starting → end state)
- **Gate**: Summarize **Starting state**, **End state**, and **Workstreams**; confirm scope before assessing stories.

### 3. Assess, triage & execute in batches
- **Do**: Follow [references/analysis-criteria.md](references/analysis-criteria.md): score each story (skipping complete/forward-stage cards), run all 5 gap dimensions naming concrete missing stories, present triage report, apply approved updates/new stories in batches of ~5, and, only after the yes above, advance eligible unblocked cards forward-only to **Ready for Research**.

### 4. Summary
- Present table: stories assessed, improved, skipped (with reason), new stories created, moved to `Ready for Research`, and any remaining cross-project concerns.
