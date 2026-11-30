---
id: 2026-11-29-skos-yaml-glossary
kind: decision
title: Write glossary terms as SKOS-shaped YAML with a JSON-LD context
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# Write glossary terms as SKOS-shaped YAML with a JSON-LD context

## Context and Problem Statement

Skills and jeff need a term format that people and agents can write by hand, and that can still feed SHACL and SPARQL checks.

## Considered Options

- SKOS-shaped YAML with a JSON-LD context
- Markdown tables with SKOS-mapped columns (today's shape; needs a parser before any gate)

## Decision Outcome

Chosen option: SKOS-shaped YAML with a shared JSON-LD `@context` (`skills/ubiquitous-language/ontology/context.jsonld`), because it is hand-writable and loads into rdflib as RDF with no Turtle authoring.
