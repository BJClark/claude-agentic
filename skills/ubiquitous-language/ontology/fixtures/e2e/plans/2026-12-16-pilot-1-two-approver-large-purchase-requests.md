---
date: 2026-12-16
last_updated: 2026-12-16
git_commit: 5cc4b34d3c579d5c617d428c8728600ac2116a63
branch: main
repository: repo
title: "PILOT-1: Two Approvals for large Purchase Requests"
ticket: "PILOT-1"
status: "draft"
kind: plan
tech_spec: research/2026-12-16-techspec-two-approver-large-purchase-requests.md
research_doc: research/2026-12-16-pilot-1-purchase-request-approval.md
decisions: [2026-12-16-two-approver-large-purchase-requests, 2026-12-16-distinct-approver-exact-identifier, 2026-12-16-name-purchase-request, 2026-12-16-name-approver]
---

# PILOT-1: Two Approvals for large Purchase Requests

## Overview

PILOT-1 (`docs/ticket.md:3-4`): a Purchase Request whose Amount is over $10,000 must hold Approvals from two different Approvers before it is approved; smaller ones keep needing one. This plan implements the tech spec's chosen approach, "Count Approvals while Pending" (`research/2026-12-16-techspec-two-approver-large-purchase-requests.md`, decision `2026-12-16-two-approver-large-purchase-requests`).

This plan was written in an unattended run. The spec is `draft` and its decision `proposed`; the plan treats the spec as if approved (the recommended option) and every choice below is Claude's recommended option, unconfirmed by a person. The plan therefore stays `draft`.

## Current State Analysis

- `PurchaseRequest` has `requester`, `amount_cents`, `status` (default `"draft"`) and an `approvals` list (`billing/models.py:5-10`); `Approval` holds `approver` and `order_id` (`billing/models.py:14-16`).
- `submit` sets `pending` from any status and keeps existing Approvals (`billing/approvals.py:4-5`).
- `approve` refuses a non-pending Purchase Request (`billing/approvals.py:9-10`) and the Requester (`billing/approvals.py:11-12`), then appends one Approval and sets `approved` (`billing/approvals.py:13-14`). It never reads the Amount, so one Approval approves any Purchase Request.
- Because `submit` works from any status, approve → submit → approve by the same Approver records that Approver twice (research doc, Key findings).
- The only caller is `tests/test_approvals.py:5-9` (one 5,000-cent happy path). Nothing is persisted; there is no API, CLI or job.
- No dependency manifest, no CI, and pytest is not installed. The existing test runs by calling the function with `python3`.

## Desired End State

- Approve on a Purchase Request with an Amount over 1,000,000 cents leaves it `pending` until Approvals from two distinct Approvers are recorded, then sets `approved`.
- An Amount of 1,000,000 cents or less still becomes `approved` on its first Approval.
- An Approver who already approved a Purchase Request is refused before anything changes.
- Submit works only on a `draft` Purchase Request; any other status raises and changes nothing.
- `submit(order)` and `approve(order, reviewer)` keep their signatures; the existing test passes unchanged.

Verify with the test command below: every acceptance behavior in the spec is a passing test.

### Key Discoveries:
- All guards in `approve` run before any mutation (`billing/approvals.py:9-12`); new guards keep that order so a refused call changes nothing.
- Errors are plain `ValueError` (`billing/approvals.py:10,12`); new ones follow suit.
- Approver distinctness reuses the exact-string comparison the Requester guard already uses (`billing/approvals.py:11`).
- Tests are plain module-level `test_` functions with bare `assert` (`tests/test_approvals.py:5-9`), so they run with or without pytest.

## Technical Decisions

| Decision | Choice | Rationale | Decision ID |
|----------|--------|-----------|-------------|
| Where "one of two Approvals" lives | Purchase Request Status keeps draft / pending / approved; progress is read from `approvals` | Settled by the spec's chosen approach | 2026-12-16-two-approver-large-purchase-requests |
| Approval Threshold boundary | Over 1,000,000 cents needs two; exactly 1,000,000 needs one | Ticket says "over $10,000"; spec open question settled on the recommended option in this unattended run | 2026-12-16-two-approver-large-purchase-requests |
| Repeat Approver | Approve raises `ValueError`; nothing is recorded | Settled by the spec: a silent ignore would hide a caller bug | 2026-12-16-two-approver-large-purchase-requests |
| Submit outside draft | Raises `ValueError`; no resubmission command is added | Spec open question settled on the recommended option: keeps Approval history and blocks carried-over Approvals; no caller resubmits today | 2026-12-16-two-approver-large-purchase-requests |
| What "distinct Approvers" means | Distinct Approver identifiers as exact strings; no case-folding or identity lookup | **durable**: any future identity work must revisit it; matches the Requester guard | 2026-12-16-distinct-approver-exact-identifier |
| Names in new code and messages | New error messages say Purchase Request and Approver; existing `order` / `reviewer` identifiers and messages untouched | Proposed naming decisions; renaming stays out of scope per the spec | 2026-12-16-name-purchase-request, 2026-12-16-name-approver |
| Approval Threshold placement | Module-level constant `APPROVAL_THRESHOLD_CENTS = 1_000_000` and a `required_approvals(order)` function in `billing/approvals.py` | plan-local: the spec asks for a named constant in `billing`, not configuration; moving it is an hour's work | — |
| Single currency | Amount compared in cents with no currency check | plan-local: spec constraint; a currency field would trigger a revisit | — |
| Test runner | Stdlib one-liner that calls every `test_` function; error cases use a small `try/except` helper, not `pytest.raises` | plan-local: pytest is not installed and the repo declares no dependencies; tests stay pytest-compatible | — |
| Phase order | Approve rule first, Submit guard second | plan-local: the threshold is the ticket; the Submit guard closes the carry-over loophole | — |

## What We're NOT Doing

- Who may act as an Approver (roles, authentication, normalizing identities such as `Bo` vs `bo`).
- Currencies other than the single implied one.
- Rejecting, withdrawing, editing, or re-opening a Purchase Request; no command returns one to draft.
- A Partially Approved status, an Approval Policy object, or a state-machine library (rejected in the spec).
- Renaming `order` / `reviewer` in existing code or messages.
- Making `approvals` private or immutable (spec risk accepted: no code appends to it outside `approve`).
- Adding pytest, a dependency manifest, or CI.
- Persistence, notifications, APIs.

## Implementation Approach

Two small vertical slices in `billing/approvals.py`, each test-first: write the phase's tests in `tests/test_approvals.py`, confirm the new ones fail on today's code, then change the code until all tests pass. Big-bang rollout: no stored data and no external callers.

## Executable Specifications (Outside-In)

No outside-in harness — n/a. Each phase still writes its unit tests before its code change.

**Test command** (used in every phase below; prints `N passed` or raises on the first failure):

```
python3 -c "import tests.test_approvals as t; fns=[f for n,f in vars(t).items() if n.startswith('test_')]; [f() for f in fns]; print(len(fns), 'passed')"
```

---

## Phase 1: A Purchase Request over $10,000 needs two distinct Approvers

### User-Visible Capability
A caller approving a Purchase Request with an Amount over $10,000 sees it stay `pending` after the first Approval and become `approved` only after a second, different Approver approves. The same Approver cannot approve twice. Purchase Requests at or under $10,000 behave as today.

### Slicing Direction
vertical

### Overview
Add the Approval Threshold and Required Approvals rule, a repeat-Approver guard, and make Approve set `approved` only when distinct Approvers reach Required Approvals.

### Changes Required:

#### 1. Tests first
**File**: `tests/test_approvals.py`
**Changes**: Add a `_raises_value_error(fn, *args)` helper and these tests (names indicative). Run the test command before the code change; the tests marked *fails today* must fail on an assertion, not an import or syntax error.

```python
def _raises_value_error(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(f"{fn.__name__} did not raise ValueError")


def _submitted(amount_cents):
    request = PurchaseRequest(id="pr-1", requester="ana", amount_cents=amount_cents)
    submit(request)
    return request
```

| Test | Behavior | Today |
|---|---|---|
| `test_threshold_amount_needs_one_approval` | 1,000,000 cents, `bo` approves → `approved` | guard (passes today) |
| `test_large_request_stays_pending_after_first_approval` | 1,000,001 cents, `bo` approves → `pending`, one Approval by `bo` | fails today: status is `approved` |
| `test_large_request_approved_by_two_distinct_approvers` | 1,000,001 cents, `bo` then `cy` → `approved`, Approvers `["bo", "cy"]` | fails today: `cy` raises "order is not pending" |
| `test_repeat_approver_is_refused` | 1,000,001 cents, `bo` twice → second raises; one Approval; `pending` | fails today: first Approve already sets `approved` |
| `test_requester_cannot_approve_large_request` | 1,000,001 cents, `ana` approves → raises; no Approvals; `pending` | guard (passes today) |
| `test_approved_request_cannot_be_approved_again` | 5,000 cents, `bo` approves, then `cy` → raises; one Approval | guard (passes today) |

#### 2. Approval rule
**File**: `billing/approvals.py`
**Changes**: Add the constant and `required_approvals`; extend `approve` (`billing/approvals.py:8-14`) with the repeat-Approver guard after the existing two, and make the status change conditional.

```python
APPROVAL_THRESHOLD_CENTS = 1_000_000


def required_approvals(order: PurchaseRequest) -> int:
    return 2 if order.amount_cents > APPROVAL_THRESHOLD_CENTS else 1


def approve(order: PurchaseRequest, reviewer: str) -> None:
    if order.status \!= "pending":
        raise ValueError("order is not pending")
    if reviewer == order.requester:
        raise ValueError("requester cannot review their own order")
    if any(approval.approver == reviewer for approval in order.approvals):
        raise ValueError("Approver has already approved this Purchase Request")
    order.approvals.append(Approval(approver=reviewer, order_id=order.id))
    distinct_approvers = {approval.approver for approval in order.approvals}
    if len(distinct_approvers) >= required_approvals(order):
        order.status = "approved"
```

### Success Criteria:

#### Automated Verification:
- [ ] Before the code change, the three *fails today* tests fail on an assertion or the expected `ValueError`, and the guards pass: test command above
- [ ] After the code change, all tests pass (7 passed, including the original `test_approves_a_pending_purchase_request` unchanged): test command above
- [ ] Module imports cleanly: `python3 -c "import billing.approvals"`

#### Manual Verification:
- [ ] Read the diff: every guard in `approve` still runs before `approvals.append`
- [ ] The new error message uses Purchase Request and Approver; the two existing messages are unchanged

**Implementation Note**: After automated verification passes, pause for manual confirmation before next phase.

---

## Phase 2: Submit only works on a draft Purchase Request, so Approvals are never carried over

### User-Visible Capability
A caller can no longer Submit a `pending` or `approved` Purchase Request. Earlier Approvals can't be carried into a new round, an Approver can't be recorded twice through resubmission, and the record of who approved is never lost.

### Slicing Direction
vertical

### Overview
Add a status guard to `submit` (`billing/approvals.py:4-5`).

### Changes Required:

#### 1. Tests first
**File**: `tests/test_approvals.py`

| Test | Behavior | Today |
|---|---|---|
| `test_submit_refuses_pending_request` | 1,000,001 cents, `bo` approves (still `pending`), Submit → raises; `pending`, one Approval | fails today: Submit doesn't raise |
| `test_submit_refuses_approved_request` | 5,000 cents, `bo` approves, Submit → raises; `approved`, one Approval | fails today: status resets to `pending` |

#### 2. Submit guard
**File**: `billing/approvals.py`

```python
def submit(order: PurchaseRequest) -> None:
    if order.status \!= "draft":
        raise ValueError("only a draft Purchase Request can be submitted")
    order.status = "pending"
```

### Success Criteria:

#### Automated Verification:
- [ ] Before the code change, both new tests fail and the Phase 1 tests still pass: test command above
- [ ] After the code change, all tests pass (9 passed): test command above

#### Manual Verification:
- [ ] Walk the spec's scenario in a `python3` REPL: `ana` submits 2,000,000 cents; `bo` approves (pending); `bo` again and `ana` are refused; `cy` approves (approved); Submit is refused and `approvals` still lists `bo`, `cy`
- [ ] No regressions: the original 5,000-cent test passes unchanged

---

## Testing Strategy

### Unit Tests:
- Threshold boundary: 1,000,000 vs 1,000,001 cents.
- First of two Approvals leaves the Purchase Request `pending` with the Approval recorded.
- Repeat Approver, Requester, and non-pending Approve each raise and change nothing.
- Submit from `pending` and `approved` raises and keeps status and Approvals.

### Integration Tests:
- None: no storage, API or second module. The spec's scenario walkthrough is the end-to-end check (Phase 2 Manual Verification).

### Manual Testing Steps:
1. Run the test command; expect `9 passed`.
2. Walk the spec's scenario in a REPL as in Phase 2.

## Performance Considerations

None. The distinct-Approver check scans a list of at most two Approvals.

## Migration Notes

Nothing is stored, so there is no data to migrate. Rollback is reverting the commit. The only behavior an outside caller could notice is that Submit now raises outside `draft`; the repo has no such caller.

## Terms introduced/changed

- Approval Threshold → billing/approval-threshold — none — the Amount, 1,000,000 cents, above which two Approvals are needed (Phase 1)
- Required Approvals → billing/required-approvals — none — distinct Approvers needed: two above the Approval Threshold, else one (Phase 1)
- Submit → billing/submit — none — makes a draft Purchase Request pending; the glossary already says "draft" (Phase 2)
- pending → billing/purchase-request-status — none — includes a large Purchase Request holding one of its two Approvals, per the existing scopeNote (Phase 1)

## References
- Ticket: `docs/ticket.md` (PILOT-1)
- Tech spec: `research/2026-12-16-techspec-two-approver-large-purchase-requests.md` · Research: `research/2026-12-16-pilot-1-purchase-request-approval.md`
- Critique: `thoughts/critique/2026-12-16-2055-critique-this-planned-approach.md`
- Decisions: `2026-12-16-two-approver-large-purchase-requests`, `2026-12-16-distinct-approver-exact-identifier`, `2026-12-16-name-purchase-request`, `2026-12-16-name-approver`
- Similar implementation: the Requester guard, `billing/approvals.py:11-12`
