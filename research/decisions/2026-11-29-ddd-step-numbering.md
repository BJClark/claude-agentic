---
id: 2026-11-29-ddd-step-numbering
kind: decision
title: Number the DDD steps 1 to 7
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Number the DDD steps 1 to 7

## Context and Problem Statement

The `/ddd` orchestrator called Define and Plan steps 6 and 7, while `ddd-define` and `ddd-plan` called themselves 7 and 8, and no step was 6.

## Considered Options

- Renumber the step skills to 6 and 7
- Change the orchestrator to 7 and 8

## Decision Outcome

Chosen option: renumber `ddd-define` to Step 6 and `ddd-plan` to Step 7, matching the orchestrator and README, so the sequence has no gap.
