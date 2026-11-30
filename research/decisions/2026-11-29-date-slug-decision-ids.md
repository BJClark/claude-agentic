---
id: 2026-11-29-date-slug-decision-ids
kind: decision
title: Use YYYY-MM-DD-slug ids for decision records
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Use YYYY-MM-DD-slug ids for decision records

## Context and Problem Statement

MADR numbers records sequentially (0001, 0002). Parallel agents and branches would collide on the next number.

## Decision Outcome

Chosen option: `YYYY-MM-DD-<slug>`, matching the file name, because it needs no shared counter. Gate 1 rejects sequential ids.
