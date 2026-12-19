---
id: 2026-12-16-name-purchase-request
kind: decision
title: Use "Purchase Request" rather than "order"
status: proposed
date: 2026-12-16
last_updated: 2026-12-16
git_commit: 5aea52c9767d5d4a69c8b2829beffa77ae7e347b
branch: main
repository: repo
decision-makers: [claude]
affects: [billing/purchase-request]
source: research/ubiquitous-language.md
---

# Use "Purchase Request" rather than "order"

## Context and Problem Statement

One object has two names. The class is `PurchaseRequest` (billing/models.py:5) and the ticket says "Purchase requests" (docs/ticket.md:3), but `submit` and `approve` name the parameter `order` (billing/approvals.py:4,8), and the field and error messages use it too (billing/models.py:16, billing/approvals.py:10,12).

## Considered Options

- Purchase Request, with `order` as a word to avoid
- Order
- Defer

## Decision Outcome

Proposed option: "Purchase Request", because the class and the ticket already use it. This was chosen in an unattended run and no person has confirmed it.
