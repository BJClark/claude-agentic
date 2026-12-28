---
name: qa
description: >-
  Walks through a ticket's acceptance criteria step-by-step in a live Chrome
  browser, records console errors and evidence per criterion, explores optional
  edge cases, and writes a QA report to research/YYYY-MM-DD-qa-ticket.md
  before syncing Linear. Use for manual browser QA after implementation (e.g.
  "QA this ticket", "verify acceptance criteria in Chrome", "test the feature
  in the browser"). Do not use for code-level plan verification without a
  browser (use validate-plan) or read-only log/DB debugging (use debug-issue).
compatibility: Requires browser automation integration (e.g. Chrome MCP) and optional Linear MCP tools.
metadata:
  category: review
  arguments: "[ticket-id | ticket-file-path]"
---

# QA Verification

Verify in a real browser that a user experiences the behavior promised by a ticket's acceptance criteria, recording visual and console evidence per criterion.

```text
Extract & confirm AC → Verify live URL & login → Test 1 criterion at a time
  → Optional edge cases → Write qa-report.md → Sync Linear* (merge gate for Done)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Browser required** | Check Chrome/browser automation early ([references/chrome-integration.md](references/chrome-integration.md)); fail cleanly if unavailable. |
| **User owns credentials** | Pause on login, 2FA, or CAPTCHA—never enter passwords or bypass challenges. |
| **One criterion at a time** | Inspect rendered UI and console errors after every action; batching hides failures. |
| **Strict verdicts, no edits** | Pure verification (never edit source). Prefer `PARTIAL` over `PASS` when uncertain. |
| **`Done` needs merged PR** | Passing QA alone never closes a ticket; `linear-ticket-status-sync` requires passing AC **and** a merged PR. |

## Workflow

### 1. Extract & confirm acceptance criteria
- **Do**: Check git context. Read local ticket file (`thoughts/shared/tickets/`) or fetch from Linear (IDs in [../linear/references/ids.md](../linear/references/ids.md)). Extract testable criteria from **Acceptance Criteria** / **Done Criteria** / checkboxes.
- **Gate**: Ask for input if omitted, or ask how to proceed if no AC exist. Confirm the numbered criteria list and inferred target URL.

### 2. Verify test environment
- **Do**: Navigate to the confirmed URL (e.g., `http://localhost:3000`, staging) and check console errors. If unreachable, stop and report—never guess passes. Pause for user login/CAPTCHA if prompted. Record baseline state.

### 3. Verify criteria one by one
- **Do**: For each criterion, announce expected outcome + action, execute in browser, inspect UI + console, and assign `PASS` / `FAIL` / `PARTIAL` / `BLOCKED` / `SKIP` with observed evidence.
- **Gate**: Confirm each result briefly with the user (accept / flag wrong / retry / skip).

### 4. Explore optional edge cases
- **Gate**: Ask whether to test empty states, boundary values, error/auth states, responsive/keyboard checks, or rapid double-clicks, or skip straight to the report.

### 5. Write report & sync
- **Artifact**: `research/YYYY-MM-DD-qa-<ticket-id>.md` using [templates/qa-report.md](templates/qa-report.md).
- Summarize `PASS / FAIL / PARTIAL / BLOCKED`, list issues, offer re-test vs keep report, and invoke `linear-ticket-status-sync` (`<TICKET-ID> qa`) when a Linear ticket ID is attached.

## Troubleshooting
- **Browser disconnected**: Share setup steps from [references/chrome-integration.md](references/chrome-integration.md) and stop.
- **Server unreachable**: Report exact URL/error and stop.
- **Missing test data**: Mark `BLOCKED` rather than guessing `PASS`.
