---
id: 2026-11-29-madr-for-all-decisions
kind: decision
title: Record all decisions as MADR 4.0 records
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Record all decisions as MADR 4.0 records

## Context and Problem Statement

Decisions lived in five unlinked formats (tech-spec frontmatter, plan tables, research notes, grill outcomes, rejection docs), and gate answers were not recorded at all.

## Considered Options

- Vocabulary decisions only
- A general MADR log across all skills

## Decision Outcome

Chosen option: MADR 4.0.0 for every durable decision, extended with `id`, `supersedes`, `affects` (concept ids) and `source` (artifact path), because `affects` links decisions to the terms they settle.
