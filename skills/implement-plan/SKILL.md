---
name: implement-plan
description: >-
  Executes an approved implementation plan phase-by-phase with automated
  verification checks and user gates between phases. Checks frontmatter approval
  before editing code, delegates each phase to an isolated developer role, and
  syncs Linear on completion. Use when an approved plan file is ready to build
  (e.g. "implement the plan", "execute Phase 2", "start implementation of
  plans/..."). Do not use for creating or revising plans (use create-plan or
  iterate-plan), validating finished code against a plan (use validate-plan), or
  driving the full ticket lifecycle (use qrspi).
compatibility: Uses git; optional subagent delegation and Linear MCP sync.
metadata:
  category: implementation
  arguments: "[plan-file-path]"
---

# Implement Plan

Orchestrate an approved implementation plan one phase at a time, delegating each phase to an isolated `developer` role so edits and test logs stay out of the main conversation.

```text
Quick (1 phase):  Read plan → Approval gate (if draft) → Delegate phase → Phase gate → Sync*
Full (multi):     Read plan → Approval gate (if draft) → Loop unchecked phases → Sync*
                  (*Linear sync runs on final phase when a ticket ID exists)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Draft plans stop** | Frontmatter `status: draft` cannot execute until a human explicitly approves the plan, any `draft` tech spec, and any `proposed` decision records. |
| **Orchestrate, do not sprawl** | When subagents are supported, do not read/edit implementation files or run verification directly in the main loop—delegate to `developer` and keep only its compact report. |
| **Trust `- [x]` checkboxes** | Resume from the first unchecked item unless the user explicitly asks to re-verify earlier phases. |
| **No scope creep on blockers** | On `blocked` or `partial`, report exact blockers and stop—never patch around failures silently or expand scope. |
| **Manual checks stay human** | Tick manual-verification checkboxes only after the user confirms they passed. |

## Inputs & Loading

- Path to a plan file (e.g., `plans/2026-12-15-billing-retries.md`), optionally naming a specific phase. If omitted, ask and wait.
- Check git branch, latest commit, and modified files. Read the full plan once to inspect phases, frontmatter `status`, and checkbox state.

## Approval gate

Check frontmatter `status:` before delegating anything:
- **If `status: draft`**: Read every record in `decisions:` and any linked `tech_spec`. Ask the user (**Approve and build** / **Stop**), naming the plan, every `proposed` record, and the spec if still `draft`.
  - If no human answers (or the run was told to assume recommended options), stop with zero edits and report what needs review.
  - On explicit human approval: set the plan (and any `draft` spec) to `approved`; set each `proposed` decision record to `accepted` and add `user` to `decision-makers`; set any record referenced by `supersedes` to `superseded`.
- **Other `status` or no `status` field**: Proceed to Execution.

## Execution Loop

### 1. Delegate target phase
- **Do**: Pick the first unchecked phase (or the requested phase). Delegate to a `developer` subagent (or isolated scope) with: absolute plan path, phase number + title, any ticket ID from plan/branch, session constraints, and the design-document rules the plan names for this phase, quoted with file and heading (when it names none, check [references/design-docs.md](references/design-docs.md)).
- **Note**: The developer implements only that phase, runs its automated verification (plus [scripts/verify.sh](scripts/verify.sh) where applicable), ticks automated checkboxes, and returns `status`, files changed, verification results, and manual checks.

### 2. Handle report & phase gate
- **`blocked` or `partial`**: Surface blockers/deviations and stop.
- **`completed`**: Summarize changed files, automated results, and pending manual checks.
- **Gate**: Ask to proceed to the next phase (once manual checks pass), fix issues first, review changes, or stop here. *(If the user explicitly asked for multiple consecutive phases, skip intermediate gates until the last requested phase.)* Only tick manual checkboxes after confirmation (via a short `developer` task or one direct edit to the plan).

### 3. Sync Linear on final phase
- When the last phase finishes and a ticket ID exists in the plan or branch (and Linear is configured), invoke `linear-ticket-status-sync` (`<TICKET-ID> implement-plan`).

## Troubleshooting

- **Plan lacks `status:`**: Confirm with the user if unsure before executing.
- **`verify.sh` reports missing config**: Run the project's actual test/lint commands listed in the plan.
- **Blocker outside plan scope**: Stop and ask whether to revise via `iterate-plan`.
