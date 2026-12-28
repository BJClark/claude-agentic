---
date: 2026-12-16
last_updated: 2026-12-16
git_commit: d6f62e61ab84db2df246de58c4c18112bdfd2e80
branch: main
repository: repo
kind: tech-spec
topic: two-approver-large-purchase-requests
status: draft
decision: 2026-12-16-two-approver-large-purchase-requests
chosen_approach: Count Approvals while Pending
chosen_by: claude
ticket: PILOT-1
pr: null
research_doc: research/2026-12-16-pilot-1-purchase-request-approval.md
supersedes: null
superseded_by: null
amends: null
complexity: standard
complexity_auto: standard
complexity_overridden_by: null
critique_run: 2026-12-16
critique_findings: "{ blockers: 1, material: 4, polish: 4 }"
critique_resolution: all addressed
linear_synced: "skipped: no Linear access in this unattended run"
---

# Tech Spec: Two Approvals for large Purchase Requests

> A Purchase Request stays pending until it holds enough Approvals from distinct Approvers: two when its Amount is over $10,000, one otherwise.
>
> Decision: `research/decisions/2026-12-16-two-approver-large-purchase-requests.md` (proposed)

This spec was produced in an unattended run. Every choice below is Claude's recommended option; no person has confirmed it, so the spec is `draft` and the decision `proposed`.

## Problem

PILOT-1 (`docs/ticket.md:3-4`): Purchase Requests over $10,000 must be approved by two different people before they count as approved; smaller ones keep needing one. Today `approve` (`billing/approvals.py:8-14`) moves any pending Purchase Request to `approved` after a single Approval and never reads the Amount, and `submit` (`billing/approvals.py:4-5`) returns a Purchase Request to `pending` from any status while keeping its Approvals, so a repeat Approver can be recorded twice. Nothing calls either function outside `tests/test_approvals.py`, and nothing is persisted.

## Scoping Brief

### Engineering (Set A)
- **Success metric**: zero Purchase Requests with an Amount over $10,000 reach `approved` without Approvals from two distinct Approvers; Purchase Requests at or under $10,000 still need exactly one.
- **Scale / SLA / Consistency**: not load-bearing. In-memory dataclasses, single caller (a test), no storage or concurrency.
- **What already exists**: `PurchaseRequest` with `amount_cents` and an `approvals` list (`billing/models.py:5-10`); `Approval(approver, order_id)` (`billing/models.py:14-16`); the Requester-cannot-approve guard (`billing/approvals.py:11`).
- **Consumers**: none in the repo besides one test.
- **Scariest failure mode**: a large Purchase Request counts as approved with fewer than two distinct, valid Approvals, via a repeat Approver, a carried-over Approval, or an Amount raised after approval.
- **Definition of done**: the acceptance behaviors below pass as tests; the existing test still passes.

### Buy-vs-build (Set C)
- **One-sentence problem**: "Require N distinct approvals, where N depends on the amount."
- **Problem category**: approval workflow / state machine.
- **Adopt vs build cost**: a state-machine library (`transitions`) or a workflow engine adds a dependency and a new idiom to replace roughly ten lines of guard logic; building is cheaper by every measure here.

## Goals & non-goals

**Goals**
- No large Purchase Request is treated as approved on one person's say-so.
- Purchase Requests at or under $10,000 keep needing exactly one Approval.
- The record of who approved a Purchase Request is never silently lost.

**Non-goals**
- Who may act as an Approver (roles, authentication, normalizing identities).
- Currencies other than the single implied one.
- Rejecting, withdrawing or editing a Purchase Request.
- Persistence, notifications, APIs.
- Renaming `order` / `reviewer` in code beyond the new error message (the naming decisions are still proposed).

## Scope

**In scope**
- The approval rule in `billing/approvals.py`, a Submit guard, and tests.

**Out of scope**
- New fields on `PurchaseRequest` or `Approval`; any new module or service.

## Constraints

- **Single currency**: the Amount is compared in cents with no currency field (`billing/models.py:8`); the Approval Threshold assumes one currency.
- **Amount is fixed once submitted**: no command changes the Amount today. Any future Amount-changing command must return the Purchase Request to draft (dropping its Approvals) rather than editing it in place.
- **Distinct means distinct identifier**: Approvers are compared as exact strings, the same rule the Requester guard already uses (`billing/approvals.py:11`). `Bo` and `bo` count as two people until identity is defined.
- **Must keep working**: `submit(order)` and `approve(order, reviewer)` keep their signatures; the existing test passes unchanged.

## Candidate approaches considered

### 1. Count Approvals while Pending ✅

**Sketch**: Purchase Request Status keeps its three values. Approve appends the Approval and moves the Purchase Request to `approved` only once the number of distinct Approvers reaches the Required Approvals for its Amount; until then it stays `pending`. Progress is read from the `approvals` list.

**Key tradeoff**: no new state or field, at the cost that "pending with one of two Approvals" is visible only by inspecting `approvals`.

**Effort**: S (two files, under a day).

**Reversibility**: cheap. No stored data, no external callers.

**Risks**:
- `approvals` is a public list; code that appends to it directly bypasses the distinct-Approver rule. No such code exists.

**Why chosen**: smallest change that meets every goal, and it keeps the glossary's three-status definition intact.

### 2. Explicit Partially Approved status

**Sketch**: add a fourth Purchase Request Status between `pending` and `approved`, entered on the first of two required Approvals.

**Key tradeoff**: a consumer can filter on "awaiting second Approval" directly, but the status set grows by one, every status check must learn it, and the glossary's Purchase Request Status definition must be reconciled. No consumer that would filter exists.

**Effort**: S. **Reversibility**: cheap today, medium once anything stores or branches on the new status.

**Why not chosen**: pays for a consumer that doesn't exist.

### 3. Approval Policy object

**Sketch**: a separate policy that maps an Amount to Required Approvals, injected into Approve, ready for more tiers or per-department rules.

**Key tradeoff**: flexible for tiers nobody has asked for; adds an abstraction with one implementation.

**Effort**: S–M. **Reversibility**: cheap.

**Why not chosen**: premature abstraction; extracting it later from one named constant costs about an hour.

### 4. Adopt a state-machine library (`transitions`) or workflow engine

**Why not chosen**: introduces the repo's first runtime dependency to express two guards.

## Chosen approach — high-level design

### Scenario walkthrough

1. The Requester `ana` Submits a 2,000,000-cent Purchase Request; it moves from `draft` to `pending`.
2. The Approver `bo` Approves: an Approval is recorded; one distinct Approver is fewer than the two Required Approvals, so it stays `pending`.
3. `bo` Approves again and is refused; `ana` tries and is refused as the Requester.
4. The Approver `cy` Approves: two distinct Approvers, so it becomes `approved`. Submitting it again is refused, so its Approvals are never dropped or reused.

### Components
- **Approve** (changed): after the existing guards, also refuses an Approver who already gave an Approval on this Purchase Request; records the Approval; sets `approved` only when distinct Approvers ≥ Required Approvals. All guards still run before any change.
- **Required Approvals** (new rule): 2 when the Amount is strictly greater than the Approval Threshold, else 1. Computed from the Amount at each Approve.
- **Approval Threshold** (new): 1,000,000 cents, a named constant in the `billing` package, not configuration. Exactly $10,000 needs one Approval.
- **Submit** (changed): allowed only from `draft`; any other status raises. This replaces today's resubmit-from-anywhere, which kept stale Approvals and allowed duplicates.

### Data
- No new entities or fields. `Approval` is unchanged. No migration (nothing is stored).

### Interfaces
- `submit` and `approve` keep their signatures.
- Two new `ValueError` cases: Submit on a non-draft Purchase Request, and Approve by an Approver who already approved. New messages use the glossary names (Purchase Request, Approver); the existing two messages are left as they are.

### Acceptance behaviors
- 1,000,000 cents, one Approval → `approved`.
- 1,000,001 cents, one Approval → still `pending`, one Approval recorded.
- 1,000,001 cents, Approvals from two distinct Approvers → `approved`.
- 1,000,001 cents, same Approver twice → second Approve raises; one Approval recorded; still `pending`.
- Requester Approves a large Purchase Request → raises, nothing recorded.
- Approve on an `approved` Purchase Request → raises (unchanged).
- Submit on a `pending` or `approved` Purchase Request → raises; status and Approvals unchanged.
- Existing test (5,000 cents, one Approval → `approved`) passes unchanged.

### Dependencies
- None.

### Rollout shape
Big-bang: one change set with its tests; there is no stored data or external caller to migrate.

## Alternatives considered (brief rationale)

- **Explicit Partially Approved status**: adds a status and a glossary reconciliation for a consumer that doesn't exist.
- **Approval Policy object**: one threshold doesn't justify a policy abstraction.
- **State-machine library / workflow engine**: a dependency to replace two guards.
- **Submit clears Approvals** (an earlier draft of this design): rejected in critique because it deletes the record of who approved.

## Open questions

- [ ] Is exactly $10,000 "over $10,000"? The design assumes no (strictly greater). — **owner**: PILOT-1 ticket owner — **by**: before the plan's test cases are written
- [ ] Is refusing Submit outside `draft` acceptable, or does some workflow need resubmission? If so it needs its own command that returns the Purchase Request to draft. — **owner**: PILOT-1 ticket owner — **by**: before merge
- [ ] Single currency confirmed? — **owner**: PILOT-1 ticket owner — **by**: before any second currency is introduced

### Resolved questions

- [x] State after the first of two Approvals — **resolved**: stays `pending`; progress lives in `approvals`.
- [x] Fate of earlier Approvals on resubmission — **resolved**: resubmission is refused, so Approvals are never carried over or dropped.

## Critique resolution

- **Findings**: { blockers: 1, material: 4, polish: 4 } (`thoughts/critique/2026-12-16-2055-critique-this-planned-approach.md`)
- **Blockers**
  - Submit clearing Approvals destroys approval history → addressed: Submit allowed only from draft; clearing removed.
- **Material**
  - Submit semantics left open → addressed: decided (draft only); residual question kept open with an owner.
  - Amount mutable after Submit → addressed: recorded as a constraint; any future Amount change returns the Purchase Request to draft.
  - Unnamed "round"/"Required Approvals" vocabulary → addressed: "round" concept removed; Approval Threshold and Required Approvals listed under Terms.
  - No acceptance behaviors → addressed: Acceptance behaviors section added.
- **Polish**: new error messages use glossary names; single currency and exact-string distinctness moved to Constraints; public `approvals` list recorded as a risk.

## Terms introduced/changed

- Approval Threshold → new in billing — propose concept — the Amount (1,000,000 cents) above which a Purchase Request needs two Approvals (Components)
- Required Approvals → new in billing — propose concept — number of distinct Approvers a Purchase Request needs to become approved: 2 above the Approval Threshold, else 1 (Components)
- Submit → billing/submit — reconcile — now allowed only from draft; the glossary definition says only "makes a Purchase Request pending" (Components)
- pending → billing/purchase-request-status — reconcile — also covers a large Purchase Request holding one of its two Approvals (Scenario walkthrough)

## Handoff

Next step: `/create-plan research/2026-12-16-techspec-two-approver-large-purchase-requests.md`, after a person confirms the chosen approach and the open questions.

The plan should:
- Treat "Chosen approach — high-level design" as the target.
- Turn the acceptance behaviors into tests first.
- Inherit the open questions as decisions to settle before merge.
