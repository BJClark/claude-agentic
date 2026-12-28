"""Purchase Request domain entity with single-reviewer approval."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class Reviewer:
    reviewer_id: str
    email: str


@dataclass
class PurchaseRequest:
    request_id: str
    customer_id: str
    amount_cents: int
    status: ApprovalStatus = ApprovalStatus.PENDING
    approvals: list[str] = field(default_factory=list)
    rejection_reason: str | None = None

    def approve(self, reviewer: Reviewer) -> None:
        if self.status == ApprovalStatus.REJECTED:
            raise ValueError("Cannot approve a rejected Purchase Request")
        if reviewer.reviewer_id not in self.approvals:
            self.approvals.append(reviewer.reviewer_id)
        self.status = ApprovalStatus.APPROVED

    def reject(self, reviewer: Reviewer, reason: str) -> None:
        if not reason.strip():
            raise ValueError("Rejection reason is required")
        self.status = ApprovalStatus.REJECTED
        self.rejection_reason = reason.strip()
