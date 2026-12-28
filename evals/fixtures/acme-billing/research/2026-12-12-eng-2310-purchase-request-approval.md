---
topic: Current Purchase Request approval flow
tags: [research, billing]
status: complete
researcher: research-codebase
ticket: ENG-2310
date: 2026-12-12
---

# Research: Purchase Request Approval Flow

## Summary
- `PurchaseRequest.approve` (`src/billing/purchase_request.py:29`) unconditionally transitions status to `approved` after a single Reviewer approval.
- `PurchaseRequest.reject` (`src/billing/purchase_request.py:36`) enforces a non-empty reason and marks status `rejected`.
- `ApprovalService` (`src/billing/approval_service.py:12`) wraps both methods and swallows all `Exception` subclasses, returning `False`.

## Executable Specification Surface
- Harness: Gherkin `.feature` files under `tests/features/purchase_request.feature` (2 scenarios, by reading, not run).
- Unit tests: `python3 -m unittest discover -s tests` (3 tests passing).

## Terminology observed
- `PurchaseRequest` -> `billing/purchase-request` — none — matches canonical `prefLabel` (`src/billing/purchase_request.py:20`)
- `order` -> `billing/purchase-request` — add hiddenLabel — used in `ApprovalService.approve_order` (`src/billing/approval_service.py:15`)
- `Reviewer` -> new in `billing` — propose concept — finance user who approves or rejects a Purchase Request (`src/billing/purchase_request.py:15`)
