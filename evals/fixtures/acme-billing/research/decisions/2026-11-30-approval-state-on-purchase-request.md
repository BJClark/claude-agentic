---
id: 2026-11-30-approval-state-on-purchase-request
kind: decision
title: Keep approval state on the Purchase Request aggregate
status: accepted
date: 2026-11-30
decision-makers: [user]
affects: [billing/purchase-request]
source: research/ddd/06-canvases.md#billing
---

# Keep approval state on the Purchase Request aggregate

## Context and Problem Statement
Approval status and reviewer approvals need strong transactional consistency with Purchase Request state transitions.

## Considered Options
- Store approval state directly on the Purchase Request aggregate
- Extract a separate Approval Service with its own table

## Decision Outcome
Chosen option: store approval state on the Purchase Request aggregate so rejection and approval invariants enforce atomically.
