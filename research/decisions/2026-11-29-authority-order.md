---
id: 2026-11-29-authority-order
kind: decision
title: DDD canvases outrank glossary schemes, which outrank conversation
status: accepted
date: 2026-11-29
decision-makers: [user]
source: plans/2026-11-29-ontology-lifecycle.md
---

# DDD canvases outrank glossary schemes, which outrank conversation

## Context and Problem Statement

DDD canvases and the glossary both claimed to define terms, and ubiquitous-language's defer-to-DDD hook never fired.

## Decision Outcome

Chosen option: DDD canvas > glossary or discovery scheme > conversation. Canvases write their terms into a scheme with `authority: ddd` and `source:` pointing at the canvas section, instead of competing with it.
