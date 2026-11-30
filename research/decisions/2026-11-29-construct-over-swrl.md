---
id: 2026-11-29-construct-over-swrl
kind: decision
title: Express ontology rules as SPARQL CONSTRUCT, not SWRL
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Express ontology rules as SPARQL CONSTRUCT, not SWRL

## Context and Problem Statement

Policy rules (alias use implies drift, supersedes is transitive, renaming a Core term needs a decision) need a rules engine.

## Decision Outcome

Chosen option: SPARQL CONSTRUCT and SHACL-AF rules run by pyshacl, because SWRL needs an OWL reasoner (Java, Pellet or HermiT), which is too heavy for markdown in git.
