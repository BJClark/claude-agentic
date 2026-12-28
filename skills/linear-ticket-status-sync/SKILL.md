---
name: linear-ticket-status-sync
description: >-
  Syncs completed skill artifacts (research docs, tech specs, plans,
  implementation progress, PR descriptions, QA reports) to a Linear ticket as a
  structured summary comment and advances ticket status forward-only. Checks
  for duplicate comments and enforces a PR-merge gate before moving QA-verified
  tickets to Done. Use after finishing a workflow stage (e.g. "sync to Linear",
  "attach this plan to ENG-1234", "advance ticket status"). Do not use for
  enriching ticket acceptance criteria (use improve-issue) or creating/searching
  tickets (use linear).
compatibility: Requires git and Linear MCP tools; uses gh CLI for PR merge checks.
metadata:
  category: linear
  arguments: "[ticket-id] [skill-name?]"
---

# Linear Ticket Status Sync

Post a concise artifact summary comment to a Linear ticket and advance its workflow status forward-only so downstream skills can work from the ticket ID alone.

```text
Fetch ticket & comments → Detect artifact → Check duplicates → Post summary comment
  → Advance status forward-only (QA → Done requires passing AC + MERGED PR)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Forward-only status** | Never move a ticket backward. Already at/past target status → comment only, leave status unchanged. |
| **QA → Done merge gate** | Require **both** all AC passing **and** associated PR `MERGED`. If `OPEN`/`DRAFT`/`CLOSED`, post comment and hold status. |
| **No duplicate comments** | Scan existing comments for matching heading (`## Research:`, `## Tech Spec:`, `## Plan:`, `## Implementation:`, `## PR:`, `## QA:`); ask replace / append / skip comment / cancel. |
| **Summaries, not dumps** | Link the artifact path and post crisp highlights—keep runs idempotent. |

## Target Status Map

See [references/skill-artifact-map.md](references/skill-artifact-map.md) for auto-detection details:
| Skill | Artifact pattern | Target status |
|---|---|---|
| `research-codebase` | `research/*.md` (not `qa-*`/`*techspec*`/`ddd/`) | `Ready for Plan` |
| `tech-spec` | `research/*-techspec-*.md` | `Ready for Plan` |
| `create-plan` | `plans/*.md` / `thoughts/shared/plans/*.md` | `In Plan` |
| `implement-plan` | Uncommitted code edits | `In Progress` |
| `describe-pr` | `prs/*_description.md` / `thoughts/shared/prs/*` | `In Review` |
| `qa` | `research/*-qa-*.md` | `Done` *(only if AC pass + PR `MERGED`)* |

## Workflow

### 1. Fetch ticket & detect artifact
- **Do**: Require a ticket ID (ask and stop if missing from args and branch). Confirm workspace (IDs in [../linear/references/ids.md](../linear/references/ids.md)). Fetch ticket + comments. Auto-detect skill from most recently modified matching file if omitted (ask if 0 or 2+ match).

### 2. Deduplicate & post summary comment
- **Gate**: Ask replace / add alongside / skip comment / cancel if a matching section heading already exists.
- **Do**: Post structured comment for the matched skill (linking path, key findings/decision/approach/phases/progress/PR URL/verdict counts).

### 3. Advance status (forward-only)
- **Do**: For `qa`, resolve PR URL via ticket attachments, `gitBranchName`, or current branch (`gh pr list --head <branch> --state all --json url,state,mergedAt --limit 1`), then run `gh pr view <url> --json state,mergedAt,isDraft`. Only `MERGED` + all AC passed advances to `Done`; if no PR exists, ask before closing. Update via team `stateId`.
- **Artifact**: Sync summary (`comment posted/skipped`, `<old> → <new>` or `unchanged`, linked path).
