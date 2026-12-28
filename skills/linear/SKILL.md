---
name: linear
description: >-
  Manages individual Linear tickets: creates issues with a problem statement and
  labels, searches and filters issues, updates workflow status, and adds
  comments and external links. Use for ticket-level CRUD and search in Linear
  (e.g. "create a Linear ticket", "search Linear for bugs", "update ENG-1234",
  "comment on OPS-92"). Do not use for initiatives, milestones, or project
  updates (use linear-pm), enriching a single ticket against DoR (use
  improve-issue), syncing skill artifacts with forward-only status (use
  linear-ticket-status-sync), or auditing a whole project (use analyze-project).
compatibility: Requires configured Linear MCP tools or CLI access.
metadata:
  category: linear
  arguments: "[action | ticket-id]"
---

# Linear Ticket Management

Handle ticket-level Linear operations—create, search, update status, comment, and attach links—aligned with the lifecycle:
`Backlog → Todo → Ready for Research → In Research → Ready for Plan → In Plan → In Progress → In Review → Done`.

```text
Confirm workspace & action → Fetch/draft details → Confirm mutation → Execute via Linear MCP → Report URL/ID
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Problem first** | Every created ticket requires a user-facing problem statement—ask if only implementation tasks were given. |
| **Centralized IDs** | Read team, state, user, and label IDs from [references/ids.md](references/ids.md) (or refresh live); never guess IDs or workspace. |
| **Structured links** | Pass external URLs via the `links` parameter, not only inline markdown links. |
| **Confirm destructive/bulk** | Never delete or bulk-modify tickets without explicit user confirmation. |
| **Ticket layer only** | Route initiatives, milestones, project updates, and project labels to `linear-pm`. |

## Workflow

### 1. Create a ticket
- **Do**: Extract problem, details, references, and stage from any source doc. Draft `## Problem to solve`, `## Key Details`, and `## References`.
- **Gate**: Confirm workspace, team, priority (`Urgent`/`High`/`Medium`/`Low`), and final draft.
- **Artifact**: Created issue (defaulting to team `Backlog` + matching labels) with returned identifier and URL.

### 2. Search tickets
- **Do**: Confirm filter criteria (status, team, keyword, or recent), query limit ~20, and show identifier, title, status, and assignee.

### 3. Update ticket status
- **Do**: Fetch current status first. Suggest the logical next stage (plus `"different status"` / `"cancel"`), confirm, and update using matching `stateId` from [references/ids.md](references/ids.md).

### 4. Add comments & links
- **Do**: Follow [references/quality-guidelines.md](references/quality-guidelines.md) (~10 lines concise insight, file paths in backticks). Update `links` first, then note what was linked in a comment.

## Troubleshooting
- **Stale IDs in `ids.md`**: Refresh teams/statuses live via Linear MCP lookup tools.
- **Ambiguous workspace**: Always confirm which workspace before mutating.
