---
name: research-codebase
description: >-
  Researches how a subsystem, data flow, or ticket works today using parallel
  read-only investigation and documents verified facts with file:line citations
  in research/YYYY-MM-DD-topic.md. Also matches observed domain terms against
  research/glossary/ and records the existing BDD/acceptance test harness. Use
  for a factual codebase deep-dive before tech-spec or create-plan (e.g.
  "research how X works", "document the Y subsystem", "map the code for Z",
  "research ENG-1234"). Do not use for debugging live errors/logs (use
  debug-issue), comparing design options (use tech-spec), or editing glossary
  files (use ubiquitous-language).
compatibility: Uses git for history; optional Linear MCP for ticket lookup and gh for GitHub permalinks.
metadata:
  category: research
  arguments: "[question | subsystem | ticket-id]"
---

# Research Codebase

Document how a part of the codebase works today so design and planning start from verified facts instead of guesses.

```text
Quick: Pin question → Read target path inline → Write factual doc → Handoff*
Full:  Pin question → Load priors → Parallel fan-out (5 tracks) → Verify & match terms
         → Write research doc → Glossary / Linear handoff*
       (*auto-skipped when absent in this repo)
```

## Sizing: Quick vs Full

| Path | When to use | What changes |
|---|---|---|
| **Quick** | Single module, narrow question, or quick lookup before a small plan | Read target files and tests inline without parallel fan-out; still verify `file:line` and check for BDD harness. |
| **Full** | Multi-file subsystem, ticket deep-dive, or unfamiliar area before `tech-spec` | Fan out across up to 6 read-only tracks (scout, flow, BDD harness, terms, prior docs). |

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Describe, don't evaluate** | Record what exists, where, and how it connects—no critiques, designs, or fixes. Note glossary/decision mismatches as facts with IDs and recommend nothing. |
| **Glossary read-only** | Record code words under **Terminology observed**; never edit `research/glossary/` (`ubiquitous-language` owns it). |
| **Verify every claim** | Read cited lines yourself before keeping any subagent claim. Run shell commands (`git log`, spec runner) directly. |
| **Explicit BDD status** | Write `"none"` explicitly if no outside-in/BDD harness exists—`create-plan` only triggers Phase 0 spec-first planning when a harness is named here. |
| **Domain terms only** | Skip generic framework words (`handler`, `service`, `client`, `repository`) unless domain-loaded. |

## Step 1: Pin the question

- **Do**: Check git branch, latest commit, modified files, and existing prior folders (`research/`, `.jeff/`, `thoughts/shared/tickets`). For a ticket ID, read `thoughts/shared/tickets/<id>*.md` or fetch from Linear and keep the ID for filename + handoff. Read explicitly named files in full.
- **Gate**: Ask what subsystem, question, or ticket to investigate if none was provided.

## Step 2: Load priors

- **Do**: Read `research/glossary/index.yml` + listed schemes (else `.jeff/glossary/`) into a label table; read frontmatter (`id`, `title`, `status`) from `research/decisions/` (else `.jeff/decisions/`); find design documents (domain design, story map, decisions) with [references/design-docs.md](references/design-docs.md) and read the parts in scope: context, rules, events, relationships, story-map step. Skip missing files silently.

## Step 3: Investigate (inline Quick or parallel Full)

- **Do**: Require `file:line` citations for every claim. On **Full**, launch up to 6 read-only tracks in parallel (or sequentially if subagents are unavailable):
  1. **Locate files** (entry points, core modules, callers, tests)
  2. **Trace behavior** (data flow, state, error paths; split across 2 tracks for independent areas)
  3. **Acceptance / BDD harness** (Cucumber/Gherkin `.feature`, `pytest-bdd`, RSpec feature/request, Playwright/Cypress+cucumber, Behave, Capybara, Robot Framework; count scenarios by reading)
  4. **Domain terms** per [references/terminology.md](references/terminology.md)
  5. **Prior artifacts** (`research/`, `plans/`, `.jeff/`, decisions touching scope, and the design documents Step 2 found, by path and heading); report where code and document differ as a fact

## Step 4: Verify and match terms

- **Do**: Read cited lines behind every claim you keep; fix inaccuracies or drop unsupported claims. Run `git log --oneline -15 -- <scope-paths>`. Run the spec runner only if dependencies are already installed (never install packages). Match observed terms against your glossary label table using [references/terminology.md](references/terminology.md).

## Step 5: Write the document

- **Do**: Fill [templates/research-doc-template.md](templates/research-doc-template.md) completely (`"None found"` for empty sections; GitHub permalinks via `gh repo view --json owner,name` only when pushed). Invoke `write-artifact` (`template: research`, `path: research/{{date}}-<ticket-lowercased-if-any>-<slug>.md`, frontmatter `topic`, `tags`, `status: complete`, `researcher: research-codebase`, optional `ticket`). Retry once on `Error:`.
- **Artifact**: `research/YYYY-MM-DD-<slug>.md`.

## Step 6: Review and hand off

- **Gate**: Share key `file:line` findings and **Terminology observed** counts; ask (1) whether to send non-`none` rows to `ubiquitous-language` (skip if none), and (2) whether to finish or research a narrower follow-up (appended under **Follow-up Research** with updated `last_updated`).
- **Handoff**: Run `ubiquitous-language` if chosen, then `linear-ticket-status-sync` (`<id> research-codebase`) if a ticket ID is attached and Linear is configured.

## Troubleshooting

- **No glossary or decisions exist**: Mark terms `propose concept` in scheme `new`; never create `research/glossary/`.
- **Spec runner missing deps**: Count scenarios by reading and mark baseline `"by reading, not run"`.
- **Prior doc cites missing file**: List under **Open Questions**; it settles nothing.
