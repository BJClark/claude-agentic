import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from billing.purchase_request import ApprovalStatus, PurchaseRequest, Reviewer


class TestPurchaseRequest(unittest.TestCase):
    def test_single_approval_marks_approved(self) -> None:
        pr = PurchaseRequest(request_id="PR-1", customer_id="C-1", amount_cents=500_00)
        reviewer = Reviewer(reviewer_id="R-1", email="alice@acme.example")
        pr.approve(reviewer)
        self.assertEqual(pr.status, ApprovalStatus.APPROVED)
        self.assertEqual(pr.approvals, ["R-1"])

    def test_rejection_prevents_subsequent_approval(self) -> None:
        pr = PurchaseRequest(request_id="PR-2", customer_id="C-1", amount_cents=1_500_00)
        reviewer = Reviewer(reviewer_id="R-1", email="alice@acme.example")
        pr.reject(reviewer, "Missing budget code")
        self.assertEqual(pr.status, ApprovalStatus.REJECTED)
        with self.assertRaises(ValueError):
            pr.approve(reviewer)

    def test_duplicate_approval_is_idempotent(self) -> None:
        pr = PurchaseRequest(request_id="PR-3", customer_id="C-2", amount_cents=250_00)
        reviewer = Reviewer(reviewer_id="R-1", email="alice@acme.example")
        pr.approve(reviewer)
        pr.approve(reviewer)
        self.assertEqual(pr.approvals, ["R-1"])


if __name__ == "__main__":
    unittest.main()
