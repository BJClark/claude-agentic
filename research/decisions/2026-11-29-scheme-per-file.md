---
id: 2026-11-29-scheme-per-file
kind: decision
title: One glossary file per scheme, plus an index
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# One glossary file per scheme, plus an index

## Context and Problem Statement

ubiquitous-language Guideline 6 said to keep one file scoped by heading, to stop independent glossaries rotting. One file per bounded context is easier to load selectively and validate.

## Decision Outcome

Chosen option: one YAML file per scheme in `research/glossary/`, listed in `index.yml`. This overrides Guideline 6; its real concern is met by a single directory and index. `research/ubiquitous-language.md` becomes the human index.
