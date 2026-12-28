Feature: Purchase Request Approval
  As a Finance Reviewer
  I want to approve or reject Purchase Requests
  So that spending stays within budget policy

  Scenario: Single reviewer approves a standard Purchase Request
    Given a pending Purchase Request for $5,000
    When Reviewer "alice" approves the Purchase Request
    Then the Purchase Request status is "approved"

  Scenario: Rejected Purchase Request cannot later be approved
    Given a Purchase Request rejected by Reviewer "alice" with reason "Missing budget code"
    When Reviewer "bob" attempts to approve the Purchase Request
    Then approval is rejected with an error
