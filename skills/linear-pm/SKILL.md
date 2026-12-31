---
name: linear-pm
description: >-
  Manages Linear strategic product-management entities above individual
  tickets: initiatives, initiative status updates, project milestones,
  project updates, and project labels. Also turns a build plan into a Linear
  project with a ticket per story, says what is safe to start, and checks
  project health. Use for roadmap, initiative, milestone, or
  stakeholder-update tasks in Linear (e.g. "create a Q2 initiative", "add a
  milestone", "post a weekly project update", "manage project labels", "turn
  build-plan.md into a Linear project with tickets"). Do not use for a
  single ticket (use linear or improve-issue), writing the build plan from a
  story map (use pm-synthesize), or auditing the quality of existing stories
  (use analyze-project).
compatibility: Requires configured Linear MCP tools with initiative, project, milestone and issue access.
metadata:
  category: linear
  arguments: "[action | build-plan-path | initiative-or-project-name]"
---

# Linear Product Management

Manage projects and what sits above them, and create a project's tickets as a set so each one can be worked on alone.

```text
Confirm workspace & entity → Read what's in Linear → Draft (tickets, order, health, start list)
  → Approve → Write → Report what is safe to start
```

## Rules & Inline Contracts

An automated runner ("the factory") may pick tickets up. It is certain to see only a ticket's own title, description and comments, and it does not wait for "blocked by" links.

| Rule | Exact Contract / Why |
|---|---|
| **Each ticket stands alone** | The description carries the facts in [references/ticket-contract.md](references/ticket-contract.md). Never write "see the project" or "as discussed". Ask for what you can't find; don't invent it. |
| **One ticket, one pull request** | Over about 400 changed lines of hand-written code, or more than one behaviour: propose a split. |
| **Creating starts nothing** | New tickets go to **Backlog**, not delegated, whatever state a build plan names. |
| **Ask before a move that starts work** | Todo, Ready for Research, Ready for Plan and In Progress can start the factory. Name each ticket, say work may start and whether it is delegated, then wait for a yes. |
| **Never start a blocked ticket** | A link does not hold it back. It stays in Backlog until its blockers are Done. |
| **Health from evidence** | Compare the status and health Linear shows with ticket states and target dates before proposing either. |
| **Draft & confirm** | Show exact text, and a health rating (`onTrack`, `atRisk`, `offTrack`), before every write. |
| **Verify IDs live** | Resolve ids live or from [references/ids.md](references/ids.md). Never guess. |

## Workflow

Pick the sections the request needs.

### 1. Turn a build plan into a project
- **Do**: Follow [references/plan-to-project.md](references/plan-to-project.md): read the plan, fill each ticket's missing facts, order and size the tickets, and check Linear for what already exists.
- **Gate**: Show the project, milestones, every ticket description, the order, and the open questions. Create nothing until approved.
- **Artifact**: Project, milestones, Backlog tickets and blocking links, with the Linear ids written back into the plan.

### 2. List what is safe to start
- **Do**: A ticket is safe when it is not started, every blocker is Done (Linear links and the plan's `Depends on`), it has no open question, and its areas overlap no ticket in progress and no ticket already on the list. Unknown areas overlap everything.
- **Artifact**: The safe tickets, then each held ticket with the reason. Listing is not starting.

### 3. Check project health
- **Do**: Read the project, its milestones, latest update and all its tickets. Report each mismatch with its evidence:
  - Planned or Backlog, with tickets started or all Done
  - every ticket Done, project or milestone still open
  - On track, with a target date passed and tickets open
  - Completed or Canceled, with tickets still open
  - no update since the facts above changed
- **Gate**: Propose status, health and target date changes; write only what is approved. No target date is changed to hide a miss without saying so.

### 4. Initiatives, milestones, updates, labels
- **Initiatives**: Create (ask type and status, draft, confirm) or edit (show current values first).
- **Projects**: Create or edit name, description, teams, initiative, status and dates.
- **Milestones**: A deliverable's name (not "Phase 1"), done criteria, optional target date.
- **Updates**: Run step 3 first, then draft Progress / Blockers / Next Steps for people outside the daily work.
- **Project labels**: Distinct from issue labels. Confirm each add or remove.

## Troubleshooting
- **Unresolved workspace, initiative or project id**: Stop and ask the user to choose from live-listed candidates.
- **A write fails partway**: Report what exists and what doesn't. Search by title before retrying, so nothing is created twice.
