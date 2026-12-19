---
date: 2026-12-16
last_updated: 2026-12-16
last_updated_by: "research-codebase"
researcher: "research-codebase"
git_commit: 5aea52c9767d5d4a69c8b2829beffa77ae7e347b
branch: main
repository: repo
topic: "How purchase request approval works (PILOT-1)"
tags: [research, billing, approvals]
status: "complete"
kind: research
ticket: PILOT-1
---

# Research: How purchase request approval works (PILOT-1)

**Date**: 2026-12-16
**Researcher**: research-codebase
**Git Commit**: 5aea52c9767d5d4a69c8b2829beffa77ae7e347b
**Branch**: main
**Repository**: repo

# Research: How purchase request approval works

**Ticket**: PILOT-1, Large purchase requests need two approvals

## Research Question

How does purchase request approval work today, for the ticket in `docs/ticket.md`? The ticket: requests over $10,000 must be approved by two different people before they count as approved; smaller ones keep needing one (`docs/ticket.md:3-4`).

## Summary

Approval is two functions that mutate an in-memory `PurchaseRequest` dataclass (`billing/models.py:4-10`). `submit` sets the status to `"pending"` (`billing/approvals.py:4-5`). `approve` checks the status and that the reviewer is not the requester, appends one `Approval`, and sets the status to `"approved"` (`billing/approvals.py:8-14`).

The approval code never reads `amount_cents` (`billing/models.py:8`), so one approval approves a request of any size. No threshold, approval count, or distinct-approver check exists in the code.

Key findings:
- One approval moves any request to `approved` (`billing/approvals.py:13-14`). A second `approve` then raises `order is not pending` (`billing/approvals.py:9-10`). Confirmed by running it on a 2,000,000-cent request.
- `submit` has no status guard (`billing/approvals.py:4-5`) and keeps existing approvals. After approve, submit, approve with the same reviewer, `approvals` holds `bo` twice. Confirmed by running it.
- The only identity rule is `reviewer \!= order.requester`, an exact string comparison (`billing/approvals.py:11`).
- No caller of `submit` or `approve` exists in the repo outside the one test (`tests/test_approvals.py:7-8`).

## Detailed Findings

### Models

**Location**: `billing/models.py:4-16`
**Purpose**: Hold the request and its approval records.
**How it works**:
- `PurchaseRequest`: `id`, `requester`, `amount_cents: int`, `status: str = "draft"`, `approvals: list` with a fresh list per instance (`billing/models.py:5-10`)
- `Approval`: `approver`, `order_id`; no timestamp (`billing/models.py:14-16`)
**Connections**: imported by `billing/approvals.py:1` and `tests/test_approvals.py:2`

### Submit and approve

**Location**: `billing/approvals.py:4-14`
**Purpose**: Move a request between states.
**How it works**:
- `submit` sets `pending` from any current status (`billing/approvals.py:5`)
- `approve` raises `ValueError("order is not pending")` (`billing/approvals.py:9-10`), then `ValueError("requester cannot review their own order")` (`billing/approvals.py:11-12`), both before any mutation
- Otherwise it appends `Approval(approver=reviewer, order_id=order.id)` and sets `approved` (`billing/approvals.py:13-14`)
**Connections**: called by `tests/test_approvals.py:7-8`; no other callers found. `billing/__init__.py` is empty.

### Not present

The tracked files are `billing/`, `tests/test_approvals.py`, `docs/ticket.md` and `.gitignore`. There is no persistence, API, CLI, job or UI, no roles or approver list, no authentication of `reviewer`, no events or notifications, no locking, and no dependency manifest or CI config.

## Code References

- `billing/models.py:5-10` - PurchaseRequest
- `billing/models.py:14-16` - Approval
- `billing/approvals.py:4-5` - submit
- `billing/approvals.py:8-14` - approve
- `tests/test_approvals.py:5-9` - the only test
- `docs/ticket.md:3-4` - the requirement

## Architecture

- **Patterns**: plain dataclasses plus module-level functions that mutate them; errors raised as `ValueError`
- **Data flow**: `PurchaseRequest` created as `draft` (`billing/models.py:9`) → `submit` (`billing/approvals.py:4`) → `approve` (`billing/approvals.py:8`) → `approved` on the same object (`billing/approvals.py:14`); nothing is stored
- **Recorded decisions**: None found

## Executable Specification Surface

No outside-in harness detected.

- **Harness**: none
- **Run command**: none documented. The test is pytest-style, but pytest is not installed in this environment and no file declares it.
- **Spec locations**: none (unit test at `tests/test_approvals.py`)
- **Step definitions**: none
- **Tag conventions**: none
- **CI integration**: none
- **Current baseline**: 1 test, passes when the function is called directly with python3 (not run through pytest)
- **Coverage of this topic**: covered: one approval of a submitted 5,000-cent request ends `approved`. Not covered: non-pending error, self-approval error, contents of `approvals`, resubmission, large amounts, a second approver.

## Terminology observed

No glossary exists (no research/glossary/ or .jeff/glossary/), so the scheme is `new`. 8 terms: 0 match, 8 need action.

| Term in code | Where | Glossary | Action | Meaning in the code |
|---|---|---|---|---|
| PurchaseRequest, order | billing/models.py:5, billing/approvals.py:4,8 | new | propose concept | request to spend that needs approval; `order` is the parameter name for the same object |
| Approval | billing/models.py:14, billing/approvals.py:13 | new | propose concept | record that one person approved one request |
| approver | billing/models.py:15, billing/approvals.py:13 | new | propose concept | person stored on an Approval |
| reviewer | billing/approvals.py:8,11,13 | new | propose concept | person passed to approve(); stored as approver |
| requester | billing/models.py:7, billing/approvals.py:11 | new | propose concept | person the request belongs to; cannot approve it |
| status: draft, pending, approved | billing/models.py:9, billing/approvals.py:5,14 | new | propose concept | Purchase Request lifecycle states |
| submit, approve | billing/approvals.py:4,8 | new | propose concept | actions that move a request between states |
| amount_cents | billing/models.py:8, tests/test_approvals.py:6 | new | propose concept | request amount in cents |

Drift rows:
- PurchaseRequest / order → new — propose concept — request to spend that needs approval (billing/models.py:5, billing/approvals.py:8)
- Approval → new — propose concept — record that one person approved one request (billing/models.py:14)
- approver → new — propose concept — person recorded on an Approval (billing/models.py:15)
- reviewer → new — propose concept — same person as approver, named differently at the call (billing/approvals.py:8,13)
- requester → new — propose concept — person the request belongs to, barred from approving it (billing/approvals.py:11)
- status: draft, pending, approved → new — propose concept — Purchase Request lifecycle states (billing/models.py:9, billing/approvals.py:5,14)
- submit, approve → new — propose concept — actions that move a request between states (billing/approvals.py:4,8)
- amount_cents → new — propose concept — request amount in cents (billing/models.py:8)

## Historical Context

- `5aea52c` "Add billing approvals" is the only commit
- No prior research, plans or decision records
- No git remote is configured, so there are no GitHub permalinks

## Open Questions

1. **Is exactly $10,000 "smaller"?** The ticket says "over $10,000" (`docs/ticket.md:3`), which reads as strictly greater than 1,000,000 cents; no code settles it.
2. **What is the request's state after the first of two approvals?** The ticket only says it does not count as approved.
3. **What happens to earlier approvals on resubmission?** The code keeps them (`billing/approvals.py:4-5`); the ticket does not say.
4. **What currency is `amount_cents`?** No currency field exists (`billing/models.py:8`).
5. **Who may approve?** Neither the code nor the ticket defines this beyond not being the requester.
6. **Are there callers or storage outside this repo?** None is visible here.

## Current Context

- **Branch**: main
- **Commit**: 5aea52c9767d5d4a69c8b2829beffa77ae7e347b
- **Repository root**: scratch pilot repo
- **Date**: 2026-12-16
