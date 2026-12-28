---
id: 2026-11-29-adopt-purchase-request
kind: decision
title: Use "Purchase Request" for the pre-approval buyer request in Billing
status: accepted
date: 2026-11-29
decision-makers: [Domain expert, Tech lead]
consulted: []
informed: [Fulfillment team]
affects: [billing/purchase-request, fulfillment/order]
source: research/ubiquitous-language.md
git_commit: 086aed27395f47a873fa43f93ecd3c53830c4db7
branch: main
repository: sample
---

# Use "Purchase Request" for the pre-approval buyer request in Billing

## Context and Problem Statement

"Order" was used in chat for both the buyer's unapproved request and the approved shipment. Which term names the request in Billing?

## Decision Drivers

- The Billing canvas already uses Purchase Request.

## Considered Options

- Purchase Request
- Order

## Decision Outcome

Chosen option: "Purchase Request", because the DDD canvas is authoritative and "Order" already means the approved shipment in Fulfillment.

### Consequences

- Good, because the two contexts no longer share an ambiguous word.
- Bad, because older tickets say "order".
