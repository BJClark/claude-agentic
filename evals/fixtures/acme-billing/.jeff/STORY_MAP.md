# Story Map: Acme Billing

## Map

### Submit & Approve Requests

#### Submission
- **S1** Requester submits a Purchase Request · R1
  - **Why**: Track spend before fulfillment starts.

#### Review
- **S2** Reviewer approves a standard Purchase Request · R1
  - **Goes wrong**: Missing budget code should trigger rejection.
- **S3** Reviewer rejects a Purchase Request with reason · R1
- **S4** Large Purchase Request requires two distinct Reviewers · R2
  - **Assumes**: Threshold is strictly over $10,000.

## Releases

### R1: Core approval flow
- **For**: Finance Reviewers
- **Outcome**: Every Purchase Request passes review before fulfillment.
- **Measure**: 100% of fulfilled requests have an approved status.
- **Walking skeleton**: S1, S2

### R2: Dual-reviewer controls
- **For**: Finance leadership
- **Outcome**: High-value spend enforces four-eyes approval.
- **Measure**: Zero single-approver requests over $10,000.
