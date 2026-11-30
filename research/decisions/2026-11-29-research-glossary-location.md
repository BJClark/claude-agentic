---
id: 2026-11-29-research-glossary-location
kind: decision
title: Keep the glossary and decisions under research/, with a .jeff/ fallback
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Keep the glossary and decisions under research/, with a .jeff/ fallback

## Context and Problem Statement

jeff and claude-agentic would otherwise each keep a glossary, which rots (ubiquitous-language Guideline 6). jeff must also stay usable with no claude-agentic tooling.

## Considered Options

- Project-root `glossary/` and `decisions/`
- `research/glossary/` and `research/decisions/` with a `.jeff/` fallback

## Decision Outcome

Chosen option: `research/glossary/` and `research/decisions/`, owned by claude-agentic. jeff writes there when they exist and falls back to `.jeff/glossary/` and `.jeff/decisions/` with the same schema; `/ubiquitous-language` offers to migrate the fallback files.
