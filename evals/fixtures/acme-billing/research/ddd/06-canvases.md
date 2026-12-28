---
ddd_step: 6
ddd_step_name: Canvases
domain: "Acme Billing"
date: 2026-11-30
status: complete
---

# Canvases: Acme Billing

## Billing Bounded Context {#billing}
- **Classification**: Core
- **Ubiquitous Language**: Purchase Request (avoid `order`), Customer (avoid `account`), User (avoid `account`)
- **Inbound**: C1, C2, C3
- **Outbound**: E2, E3 (via P1)

## Aggregate: PurchaseRequest
- **Invariants**: Rejected Purchase Request cannot be approved (E4); rejection requires non-empty reason.
- **Lifecycle**:
```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> approved: C2 / E2
  pending --> rejected: C3 / E3
  rejected --> [*]
```
