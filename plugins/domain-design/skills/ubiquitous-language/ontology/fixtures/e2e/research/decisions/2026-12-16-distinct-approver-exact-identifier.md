---
id: 2026-12-16-distinct-approver-exact-identifier
kind: decision
title: Distinct Approvers are compared by exact identifier
status: proposed
date: 2026-12-16
last_updated: 2026-12-16
git_commit: 5cc4b34d3c579d5c617d428c8728600ac2116a63
branch: main
repository: repo
decision-makers: [claude]
affects: [billing/approver, billing/required-approvals]
source: plans/2026-12-16-pilot-1-two-approver-large-purchase-requests.md
---

# Distinct Approvers are compared by exact identifier

## Context and Problem Statement
PILOT-1 (docs/ticket.md:3-4) requires a Purchase Request over $10,000 to be approved by "two different people". The code has no notion of identity beyond the string passed to approve; the Requester guard compares strings exactly (billing/approvals.py:11). What makes two Approvers distinct when counting Required Approvals and refusing a repeat Approver?

## Considered Options
- Exact identifier: two Approvers are distinct when their identifier strings differ, the same rule as the Requester guard
- Normalized identifier: case-fold and trim before comparing
- Identity lookup: resolve identifiers to people through a directory before comparing

## Decision Outcome
Proposed option: "Exact identifier", because identity and roles are out of scope for PILOT-1, no directory exists, and using the Requester guard's rule keeps both checks consistent. This was chosen in an unattended run and no person has confirmed it.

### Consequences
- Good: no new dependency or identity model; the Requester and repeat-Approver guards agree.
- Bad: `Bo` and `bo` count as two Approvers; the four-eyes guarantee is only as strong as the caller's identifiers.
- Neutral: any future identity or normalization work must revisit this record and both guards together.

## More Information
Plan: plans/2026-12-16-pilot-1-two-approver-large-purchase-requests.md (Technical Decisions). Tech spec constraint "Distinct means distinct identifier": research/2026-12-16-techspec-two-approver-large-purchase-requests.md
