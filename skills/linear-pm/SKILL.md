---
name: linear-pm
description: >-
  Manages Linear strategic product-management entities above individual
  tickets: initiatives, initiative status updates, project milestones, project
  updates, and project labels. Use for roadmap, initiative, milestone, or
  stakeholder-update tasks in Linear (e.g. "create a Q2 initiative", "add a
  milestone", "post a weekly project update", "manage project labels"). Do not
  use for individual issue CRUD/search (use linear), synthesizing a story map
  into a build plan file (use pm-synthesize), or auditing project story quality
  (use analyze-project).
compatibility: Requires configured Linear MCP tools with initiative/project/milestone access.
metadata:
  category: linear
  arguments: "[action | initiative-or-project-name]"
---

# Linear Product Management

Manage Linear's strategic hierarchy above individual issues: `Initiatives → Projects → Milestones / Project Updates / Project Labels` (issues belong to `linear`).

```text
Confirm workspace & entity → Fetch current state → Draft update/entity (+ health) → Confirm → Publish
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Verify IDs live** | Confirm workspace and resolve entity IDs live or via [references/ids.md](references/ids.md) / `../linear/references/ids.md`—never guess UUIDs. |
| **Draft & confirm** | Show exact text and health rating (`onTrack`, `atRisk`, `offTrack`) before every write. |
| **Honest health** | Prefer early `atRisk` over surprise `offTrack` later. |
| **Strategic layer only** | Route individual tickets to `linear`. |

## Workflow

Use configured Linear MCP tools for the confirmed workspace:
- **Initiatives**: Create (ask type + status `backlog`/`planned`/`active`, draft, confirm) or edit (fetch current values, ask changes, confirm).
- **Initiative status updates**: Identify initiative → ask health → draft progress/wins/blockers/next steps → confirm → publish.
- **Project milestones**: Identify project → deliverable-based name (not `"Phase 1"`), done criteria, optional target date (3–7 per project) → confirm → create.
- **Project updates**: Identify project → ask health → draft **Progress / Blockers / Next Steps** for stakeholders outside daily work → confirm → publish.
- **Project labels**: List available project labels (distinct from issue labels) → confirm add/remove (quarter, team, theme, initiative).
- **Search / list**: Return concise tables for initiatives, milestones, or projects.

## Troubleshooting
- **Unresolved workspace, initiative, or project ID**: Stop and ask user to choose from live-listed candidates.
