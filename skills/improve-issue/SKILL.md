---
name: improve-issue
description: >-
  Enriches a single Linear or GitHub ticket with acceptance criteria, edge cases,
  dependencies, and relevant project-doc context, then advances Linear status
  forward-only to Ready for Research. Use when kicking off, clarifying, or refining
  one ticket before research or planning (e.g. "improve ENG-1234", "clarify #123",
  "get this ticket ready for research"). Do not use for auditing an entire Linear
  project (use analyze-project) or for general ticket CRUD/search (use linear).
compatibility: Requires Linear MCP tools or CLI for Linear issues, or gh CLI for GitHub issues.
metadata:
  category: planning
  arguments: "[ENG-1234 | #123 | github-issue-url]"
---

# Improve Issue

Enrich one Linear or GitHub ticket so an engineer has everything needed to start research or planning, then advance Linear tickets forward-only to **Ready for Research**.

```text
Quick: Fetch ticket → Light DoR check → Confirm & append missing gaps → Advance status*
Full:  Fetch ticket → Triage type + size check → Full DoR + artifact search
         → Clarify gaps → Preview & append → Advance Linear status*
       (*Linear only, forward-only; skipped for GitHub)
```

## Sizing: Quick vs Full

| Path | When to use | What changes |
|---|---|---|
| **Quick** | Well-scoped bug, chore, or small ticket already mostly clear | Check Core items + single contextual check inline; append only real gaps (or skip edits if already ready). |
| **Full** | Ambiguous feature, migration, or sparse ticket | Run full ticket-type triage, INVEST-Small size check, prior-artifact search, and step-by-step gap clarification. |

## Rules & Inline Contracts

Top rules folded from [references/enrichment-checklist.md](references/enrichment-checklist.md):

| Rule | Exact Contract / Why |
|---|---|
| **Append, never overwrite** | Preserve the author's original description and append enriched sections beneath it. |
| **Split oversized tickets first** | If scope exceeds one sprint (INVEST-Small), flag it and ask to split *before* polishing details. |
| **No `N/A` padding** | Check Core criteria always; apply only contextual items matching the triaged ticket type (feature / bug / chore / migration / spike). |
| **Docs only, no deep code** | Check `research/`, `plans/`, `.jeff/`—deep source investigation belongs to `research-codebase`. |
| **Forward-only status** | Linear only: advance to `Ready for Research` only if currently earlier (`Backlog` / `Todo`). Never move backward; skip completely for GitHub. |
| **Centralized IDs** | Resolve Linear workspace/team/state IDs from [../linear/references/ids.md](../linear/references/ids.md) (ask if ambiguous). |
| **Brief before asking** | Present context + options with concrete substance—never ask `"should I ask questions?"` or bare yes/no. |

## Process Steps

### 1. Parse input & fetch the ticket
- **Do**: Check git branch/commit. Detect Linear (`<TEAM>-<NUMBER>`) vs GitHub (`#<number>` or issue URL). Fetch Linear tickets from `thoughts/shared/tickets/<ID>*.md` or configured Linear MCP/CLI; fetch GitHub issues via `gh issue view <number> --json title,body,comments,labels,assignees`. Record linked docs/PRs.
- **Gate**: Ask for a ticket identifier if omitted, or platform if ambiguous.

### 2. Triage & assess Definition of Ready
- **Do**: Classify ticket type and score Core criteria (problem, actors, acceptance criteria, out-of-scope, dependencies, size, edge cases, observability, context, ambiguities) plus only relevant contextual items from [references/enrichment-checklist.md](references/enrichment-checklist.md). Search `research/`, `plans/`, and `.jeff/` for prior context on **Full** runs. Find design documents (domain design, story map, decisions) with [references/design-docs.md](references/design-docs.md) and take from them the user, story-map step, release, and the rules that decide what a right result is.
- **Gate**: If >1 sprint, flag and ask how to split before enriching.

### 3. Clarify gaps, preview & append
- **Do**: Close a gap that a design document settles with its rule and a citation instead of a question. Walk through the remaining technical gaps (constraints, edge cases, integration points) using concrete options. Keep additions scannable with links to source docs. If the ticket already meets DoR, say so and skip unnecessary edits.
- **Gate**: Show a concise preview of appended sections and confirm before editing the ticket.
- **Artifact**: Updated ticket description (original preserved + approved additions appended).

### 4. Advance Linear status (Linear only)
- **Do**: Skip for GitHub. Compare current state against `Backlog → Todo → Ready for Research → In Research → Ready for Plan → In Plan → In Progress → In Review → Done`. Update via `stateId` from [../linear/references/ids.md](../linear/references/ids.md) only if currently **before** `Ready for Research`.
- **Handoff**: Report sections appended, clarifications resolved, artifacts linked, status change (`<old> → Ready for Research` / `unchanged` / `skipped (GitHub)`), and suggest `research-codebase` (or `create-plan` if already researched).

## Troubleshooting

- **Ticket already ready**: Say so explicitly and advance status only (if earlier than `Ready for Research`).
- **Workspace or state ID ambiguous**: Ask the user instead of guessing.
- **`gh` unauthenticated**: Ask user to run `gh auth status` / `gh repo set-default`, or paste the issue body.
