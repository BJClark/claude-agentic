---
id: 2026-12-16-name-approver
kind: decision
title: Use "Approver" rather than "reviewer"
status: proposed
date: 2026-12-16
last_updated: 2026-12-16
git_commit: 5aea52c9767d5d4a69c8b2829beffa77ae7e347b
branch: main
repository: repo
decision-makers: [claude]
affects: [billing/approver]
source: research/ubiquitous-language.md
---

# Use "Approver" rather than "reviewer"

## Context and Problem Statement

One person has two names. `approve` takes a `reviewer` (billing/approvals.py:8) and the self-approval error says "review" (billing/approvals.py:12), but the stored record calls the same person `approver` (billing/approvals.py:13, billing/models.py:15). The ticket says "two different people" (docs/ticket.md:3).

## Considered Options

- Approver, with `reviewer` as a word to avoid
- Reviewer
- Defer

## Decision Outcome

Proposed option: "Approver", because it is the stored field name and matches the action `approve`. This was chosen in an unattended run and no person has confirmed it.
