"""Intentionally shallow wrapper service with broad exception swallowing.

Kept in the fixture repo so critique and improve-codebase-architecture evals
have concrete code smells anchored to file:line references.
"""

from __future__ import annotations

from .purchase_request import PurchaseRequest, Reviewer


class ApprovalService:
    """Thin pass-through around PurchaseRequest.approve."""

    def approve_order(self, order: PurchaseRequest, reviewer: Reviewer) -> bool:
        try:
            order.approve(reviewer)
            return True
        except Exception:
            return False

    def reject_order(self, order: PurchaseRequest, reviewer: Reviewer, reason: str) -> bool:
        try:
            order.reject(reviewer, reason)
            return True
        except Exception:
            return False
