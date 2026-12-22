---
name: implement-plan
description: "Implement technical plans phase-by-phase with automated verification and phase gates between phases. Use when you have an approved plan file and are ready to execute it. Triggers on 'implement the plan', 'execute this plan', 'start implementation'."
model: sonnet
allowed-tools: Read, Grep, Glob, Edit, Bash(git *), Task, TodoWrite, AskUserQuestion, Skill
argument-hint: [plan-file-path]
---

# Implement Plan

Implement the approved technical plan at: **$ARGUMENTS**

You are an orchestrator. Each phase of the plan is implemented by a `developer` subagent in an isolated context — your job is to delegate, gate, and sync. Do NOT read implementation files, make edits, or run verification yourself; the subagent does that and returns a compact report.

## Current Context

- **Branch**: !`git branch --show-current`
- **Last Commit**: !`git log -1 --oneline`
- **Modified Files**: !`git status --short`

## Getting Started

When given a plan path:
- Read the plan file once, fully (no limit/offset) — you need its structure, phase list, and current checkbox state
- Identify the first unchecked phase (or the phase the user specified)
- If no plan path was provided, ask for one and wait

## Approval gate

Before delegating anything, check the plan's frontmatter `status`. A `draft` plan is not built until a person approves it. Other values, or no `status`, carry on.

For a `draft` plan, read the decision records in its `decisions:` list and its `tech_spec`, then ask with AskUserQuestion, naming the plan, every record still `proposed`, and the spec if it is `draft`:
- **Approve and build**
- **Stop**

Only a person's answer approves. If AskUserQuestion is unavailable or gets no reply, or the run was told to take recommended options, stop without changing any file and report what needs review.

On approval, use `Edit` to set the plan and a `draft` spec to `approved`, and each `proposed` record in that list to `accepted`, adding `user` to its `decision-makers`. If an accepted record has a `supersedes`, set the old record's `status` to `superseded`.

## Per-Phase Loop

For each phase you intend to implement:

### 1. Delegate implementation

Spawn a `developer` subagent via the `Task` tool:

- `subagent_type`: `"developer"`
- `description`: short, e.g. `"Implement phase N of <plan>"`
- `prompt`: include
  - Absolute path to the plan file
  - Which phase to implement (number + title)
  - The Linear ticket identifier if one is present in the plan or branch name
  - Any relevant constraint the user has already communicated in this session

The subagent will read the plan and files itself, implement the phase, run verification, update plan checkboxes, and return a structured report. Its tool calls do NOT accumulate in your context.

### 2. Handle the report

If the subagent reports `status: blocked` or `partial`, surface the blockers/divergences to the user and stop. Do not paper over failures by spawning another subagent.

If the subagent reports `status: completed`, proceed to the gate.

### 3. Phase Gate

Use `AskUserQuestion` to gate progression:

- Question: `Phase [N] Complete - Ready for Manual Verification`
- Summarize what the subagent reported (files changed, verification results)
- List the manual verification items the subagent returned
- Options covering: proceed to next phase, fix issues first, review changes, stop here

If the user asked you to execute multiple phases consecutively, skip the gate until the last one. Otherwise assume one phase per invocation.

Do not tick manual-verification checkboxes in the plan yourself — only do so after the user confirms the manual steps passed, by spawning a short `developer` task to tick them (or ask the user to confirm and then use `Edit` on the plan once, if that's cheaper).

## Resuming Work

If the plan has existing `- [x]` checkmarks:
- Trust that completed work is done
- Ask the subagent to pick up from the first unchecked item in the targeted phase
- Do not re-verify previous phases unless the user asks

## Linear Sync

When the last phase of the plan is complete, if a Linear ticket was detected in the plan or the current branch name, invoke `/linear-ticket-status-sync [TICKET-ID] implement-plan` via the `Skill` tool to sync progress and advance the ticket status.

## What NOT to do here

- Do not `Read` or `Edit` source files the plan references — delegate to the subagent
- Do not run `make check test` or other verification — the subagent does that
- Do not use `Bash` for anything except the context-gathering `git` calls at the top
- Do not expand the plan's scope in response to a blocker — stop and ask the user
