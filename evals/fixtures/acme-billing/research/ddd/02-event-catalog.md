---
ddd_step: 2
ddd_step_name: EventStorming
domain: "Acme Billing"
date: 2026-11-28
status: complete
---

# Event Catalog: Acme Billing

## Events
| ID | Event | Triggered By | Description |
|---|---|---|---|
| E1 | PurchaseRequestSubmitted | C1 | Buyer submits a pending Purchase Request |
| E2 | PurchaseRequestApproved | C2 | Finance Reviewer approves the request |
| E3 | PurchaseRequestRejected | C3 | Finance Reviewer rejects the request with reason |
| E4 | ApprovalRejectedInvalidState | C2 | Attempt to approve a rejected request fails |

## Commands
| ID | Command | Actor | Resulting Events |
|---|---|---|---|
| C1 | SubmitPurchaseRequest | A1 | E1 |
| C2 | ApprovePurchaseRequest | A2 | E2, E4 |
| C3 | RejectPurchaseRequest | A2 | E3 |

## Actors
| ID | Actor |
|---|---|
| A1 | Requester |
| A2 | Reviewer |

## Policies
| ID | Policy |
|---|---|
| P1 | Whenever E2 occurs, notify fulfillment webhook |

## Read Models
| ID | Read Model |
|---|---|
| R1 | PendingApprovalQueue |
