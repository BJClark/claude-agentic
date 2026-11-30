---
id: 2026-11-29-contract-in-hub-skill
kind: decision
title: Ship the ontology contract and checker inside the ubiquitous-language skill
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Ship the ontology contract and checker inside the ubiquitous-language skill

## Context and Problem Statement

The plan put `ontology/` and `scripts/ontology-check` at the repo root, but `scripts/install.sh` only syncs `skills/`, `commands/` and `agents/`, so other projects could never run the gates.

## Considered Options

- Inside ubiquitous-language
- Top level, plus extending install.sh
- Top level, repo-only

## Decision Outcome

Chosen option: `skills/ubiquitous-language/ontology/` and `skills/ubiquitous-language/scripts/ontology-check`. They install with the skill; other skills call `~/.claude/skills/ubiquitous-language/scripts/ontology-check`.
