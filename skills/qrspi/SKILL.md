---
name: qrspi
description: >-
  Orchestrates a Linear ticket through the Q-R-S-P-I lifecycle (Qualify,
  Research, Spec, Plan, Implement, PR), running one stage per invocation with
  state tracked in thoughts/shared/qrspi/, anti-loop halting, draft-plan
  approval gating, and optional multi-ticket worktree fan-out. Use when
  stepping a ticket through the full lifecycle pipeline (e.g. "drive ENG-550
  through QRSPI", "run the next stage for ENG-101"). Do not use for executing
  an already-approved plan directly (use implement-plan) or enriching a single
  ticket once (use improve-issue).
compatibility: Uses git and Linear MCP tools; optional gh CLI, loop scheduling, and Rex for multi-ticket fan-out.
metadata:
  category: implementation
  arguments: "[TICKET-ID ...]"
  recommended-tier: high
---

# QRSPI Orchestrator

Advance a Linear ticket through **Q → R → S → P → I** one stage per invocation, tracking state in `thoughts/shared/qrspi/<ticket>.md` so repeated or looped runs stay safe and resumable.

```text
Backlog/Todo → improve-issue → Ready for Research → research-codebase (+ tech-spec?)
  → Ready for Plan → create-plan → In Plan → implement-plan → In Progress → describe-pr → In Review → babysit-pr
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **One stage per run** | Check state, dispatch at most one stage skill, update state file, and stop cleanly. |
| **Gate before side effects** | Confirm before editing tickets, creating plans, changing code, or handing off to `babysit-pr`. (Unattended runs without human gates need a high-reasoning model tier.) |
| **Never auto-approve `draft`** | If plan frontmatter is `status: draft`, set `halt: awaiting-approval` and stop—human approval happens inside `implement-plan`. |
| **Anti-loop safety** | At `attempt_count >= 2` on the same stage without Linear status advancing, set `halt: blocked` and stop. |
| **State file fields** | `ticket`, `last_status`, `last_stage`, `attempt_count` (reset to `0` on status change), `halt` (`null \| needs-user \| blocked \| awaiting-approval \| terminal`), `updated`. |

## Workflow

### 1. Check state, live status & guards
- **Do**: Check git context. For 2+ ticket IDs with Rex ([references/rex.md](references/rex.md)), ask before opening one tab/worktree per ticket and stop. Otherwise read `thoughts/shared/qrspi/<ticket>.md` if present (do not create the folder early).
  - `halt: awaiting-approval` → clear to `null` only if plan is no longer `draft`. Any other non-null `halt` → report reason and stop.
  - Fetch live Linear status (IDs in [../linear/references/ids.md](../linear/references/ids.md)). Show ticket, status, last stage, attempts, next stage, expected artifact, and whether a gate applies.
  - Increment `attempt_count` if `last_stage` matches next stage and status did not advance; halt `blocked` at `>= 2`.
- **Gate**: Ask for a ticket ID if omitted.

### 2. Dispatch one stage
| Linear status | Dispatch | Notes |
|---|---|---|
| Backlog / Todo | `improve-issue` | Confirm first; re-fetch status after |
| Ready for Research | `research-codebase` | Read-only (no pre-gate); after return ask whether to run `tech-spec` |
| Ready for Plan | `create-plan` | Confirm first; re-fetch status after |
| In Plan | `implement-plan` | Check plan `status:` first (`draft` → `halt: awaiting-approval` and stop) |
| In Progress | `describe-pr` / `implement-plan` | Check `gh pr view`; ask which if PR exists |
| In Review | `babysit-pr` | Confirm first; hand off and set `halt: terminal` |
| Done | Stop | Set `halt: terminal` |

On `blocked`/`partial`, set `halt: needs-user`, save note, and stop.

### 3. Update state & finish
- **Artifact**: Write updated `thoughts/shared/qrspi/<ticket>.md` (optionally rename Rex tab to `<TICKET> · <last_stage>` or `<TICKET> · HALTED (<halt>)` per [references/rex.md](references/rex.md)).

## Troubleshooting
- **Reset halt**: Edit state file `halt: null` and re-run.
- **Multiple plan files match**: Ask which plan before dispatching `implement-plan`.
