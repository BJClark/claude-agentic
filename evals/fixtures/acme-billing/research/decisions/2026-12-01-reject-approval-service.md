---
id: 2026-12-01-reject-approval-service
kind: decision
title: Reject extracting a standalone Approval Service
status: rejected
date: 2026-12-01
decision-makers: [user]
affects: [billing/purchase-request]
source: src/billing/approval_service.py
---

# Reject extracting a standalone Approval Service

## Context and Problem Statement
A separate ApprovalService wrapper was proposed to centralize approval logic outside PurchaseRequest.

## Considered Options
- Keep ApprovalService as a standalone module
- Keep approval invariants directly on PurchaseRequest

## Decision Outcome
Rejected extracting a standalone Approval Service because it creates a shallow pass-through and splits approval invariants across two modules.
