---
id: 2026-12-16-two-approver-large-purchase-requests
kind: decision
title: Large Purchase Requests count distinct Approvals while Pending
status: proposed
date: 2026-12-16
last_updated: 2026-12-16
git_commit: d6f62e61ab84db2df246de58c4c18112bdfd2e80
branch: main
repository: repo
decision-makers: [claude]
affects: [billing/purchase-request, billing/approve, billing/submit, billing/purchase-request-status]
source: research/2026-12-16-techspec-two-approver-large-purchase-requests.md
---

# Large Purchase Requests count distinct Approvals while Pending

## Context and Problem Statement

PILOT-1 (docs/ticket.md:3-4): Purchase Requests over $10,000 need Approvals from two different people before they count as approved; smaller ones need one. Today Approve sets approved after one Approval regardless of Amount (billing/approvals.py:8-14), and Submit resets to pending from any status while keeping old Approvals (billing/approvals.py:4-5). Where does the "one of two Approvals" state live, and how are stale or duplicate Approvals prevented?

## Considered Options

- Count Approvals while Pending: keep three statuses; Approve sets approved once distinct Approvers reach Required Approvals (2 above 1,000,000 cents, else 1); Submit only from draft
- Explicit Partially Approved status: a fourth Purchase Request Status between pending and approved
- Approval Policy object: injectable rule mapping Amount to Required Approvals
- Adopt a state-machine library (`transitions`) or workflow engine
- Submit clears Approvals on resubmission (variant of the first option, rejected in critique)

## Decision Outcome

Proposed option: "Count Approvals while Pending", because it meets the ticket with no new status, field, abstraction or dependency, and keeps the glossary's three-status Purchase Request Status. Submit is restricted to draft so Approvals are never carried over or deleted. This was chosen in an unattended run and no person has confirmed it.

### Consequences

- Good: two guards and one constant; no data migration; existing signatures and test unchanged.
- Good: the full Approval history of a Purchase Request is preserved.
- Bad: "awaiting second Approval" is visible only by inspecting the Approvals, not the status.
- Bad: resubmitting a pending or approved Purchase Request, allowed today, now raises.
- Neutral: exactly $10,000 needs one Approval (strictly greater than), pending confirmation.

## More Information

Tech spec: research/2026-12-16-techspec-two-approver-large-purchase-requests.md
No earlier spec or decision is superseded; the proposed naming decisions 2026-12-16-name-purchase-request and 2026-12-16-name-approver are consistent with this one.
