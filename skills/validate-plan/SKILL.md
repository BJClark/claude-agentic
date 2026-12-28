---
name: validate-plan
description: >-
  Validates finished code changes against an implementation plan file, running
  all listed automated verification checks, comparing actual code to every
  checked phase, and surfacing deviations, regressions, and remaining manual
  checks. Use after implementation is complete to verify fidelity to the plan
  (e.g. "validate this plan", "check if code matches plans/...", "verify all
  plan checkboxes"). Do not use for executing remaining plan phases (use
  implement-plan), revising the plan (use iterate-plan), or interactive Chrome
  QA (use qa).
compatibility: Uses git and the repo's test/lint commands; optional subagent delegation.
metadata:
  category: review
  arguments: "[plan-file-path]"
---

# Validate Plan

Audit completed code changes against every phase, criterion, and automated check in a plan file—without changing scope or faking unrun manual checks.

```text
Locate & read plan → Run all automated checks & inspect diffs → Present PASS/PARTIAL/FAIL summary + findings
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Report every finding** | Tag all deviations/issues with severity (`critical` / `major` / `minor`) and confidence (`high` / `medium` / `low`); do not pre-filter. |
| **Run every listed check** | Execute all **Automated Verification** commands and report exact pass/fail output. |
| **Manual stays manual** | Leave unrun manual checks clearly marked as awaiting human verification. |
| **Never guess the plan** | If omitted and multiple files exist in `plans/`, list candidates and ask. |

## Workflow

### 1. Locate & read plan
- **Do**: Locate the provided plan (or search `plans/` and `thoughts/shared/plans/`; ask if ambiguous). Read it in full for phases, `- [x]`/`- [ ]` checkboxes, automated commands, and manual steps.

### 2. Verify implementation
- **Do**: Delegate to `qa-engineer` if supported (or inspect directly read-only): verify actual code matches every checked phase, run every listed automated check, inspect schema/diffs/test coverage/error handling, and record all deviations and unrun manual checks.

### 3. Present summary & report
- **Artifact**: Executive summary (`Overall status: PASS | PARTIAL | FAIL`, `Phases complete`, `Automated checks`, `Manual checks awaiting human verification`) above the full phase-by-phase report. Typical sequence: `implement-plan` → `commit` → `validate-plan` → `describe-pr`.
