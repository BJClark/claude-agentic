---
kind: tech-spec
title: "Two-Reviewer Approval on PurchaseRequest Aggregate"
ticket: ENG-2310
status: approved
chosen_approach: "Enforce two-distinct-reviewer state machine directly on PurchaseRequest"
decision: 2026-11-30-approval-state-on-purchase-request
research_doc: research/2026-12-12-eng-2310-purchase-request-approval.md
date: 2026-12-13
---

# Tech Spec: Two-Reviewer Approval

## Scoping Brief
- Success metric: 0 Purchase Requests > $10,000 approved by fewer than 2 distinct Reviewers.
- Scariest failure: same Reviewer double-clicking counts as 2 approvals.

## Approaches Compared
1. **State on `PurchaseRequest` aggregate** (chosen, 2 days, zero new services, honors `2026-11-30-approval-state-on-purchase-request`).
2. **Standalone `ApprovalService`** (rejected: contradicts `2026-12-01-reject-approval-service`, adds indirection with no scaling gain).

## Open Questions
- Confirm exact boundary at $10,000.00 (owner: Finance, forcing function: before Phase 1).
