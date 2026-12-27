---
date: 2026-11-29
title: Ontology lifecycle (identify → build → decide → use) across claude-agentic and jeff
status: in-progress
kind: plan
research: research/2026-11-29-skill-builder-ontology-lifecycle.md
---

# Ontology Lifecycle Implementation Plan

## Overview

Give our skills one shared, standards-based ontology. Skills **identify** domain terms and **build** them into SKOS concept schemes. They **record decisions** as MADR records linked to the terms those decisions affect. Other skills **use** the result as a guardrail through layered gates:

- **Gate 1** (JSON Schema, reads the taxonomy) asks: is it well formed?
- **Gate 2** (SHACL, reads the ontology) asks: does it fit the shape?
- **Gate 2** (SPARQL, reads the knowledge graph) asks: is the claim true?
- **Rules** (SPARQL CONSTRUCT, in place of SWRL) answer: what does policy allow?

## Current State Analysis

The full audit, with file:line hooks for every skill, is in `research/2026-11-29-skill-builder-ontology-lifecycle.md`. In short:

- `ubiquitous-language` is the only glossary writer. It writes one markdown file, `research/ubiquitous-language.md`, which is already SKOS-shaped in spirit.
- Its defer-to-DDD hook is dead. The glob at `skills/ubiquitous-language/SKILL.md:55` never matches `research/ddd/06-canvases.md`.
- Only `grill-me` and `improve-codebase-architecture` read the glossary. `critique` has language principles (P02, P16, P19) but no data to check them against.
- Decisions live in five unlinked formats, and some are not recorded at all (babysit-pr and qrspi gate answers).
- jeff has a rich implicit ontology (Patton, Torres, Klein; IDs O#, H#, T#, P#) but no glossary or decision log. It must stay usable with no tooling.
- Drift already exists inside our own skills:
  - stale DDD layout in `agents/researcher.md:89-94` and `agents/scout.md:34-39`
  - DDD step numbering disagrees (`skills/ddd/SKILL.md:83,89` vs `ddd-define:9`, `ddd-plan:9`)
  - create-plan's decision location conflicts (`SKILL.md:94` vs `:131`)
- `python3` 3.13 is available. `rdflib` and `pyshacl` are not installed.

## Desired End State

- `claude-agentic/ontology/` ships the **methodology ontology**: the JSON-LD context, taxonomy JSON Schema, methodology classes, SHACL shapes, and SPARQL checks and rules.
- Each target project holds its **knowledge graph** in two places:
  - `research/glossary/<scheme>.yml`: one SKOS ConceptScheme per bounded context or vocabulary
  - `research/decisions/YYYY-MM-DD-<slug>.md`: MADR 4.0 plus `id`/`supersedes`/`affects`
  - jeff falls back to `.jeff/glossary/` and `.jeff/decisions/` when `research/` is absent.
- `scripts/ontology-check` runs both gates. Gate 1 needs no dependencies; Gate 2 runs through `uv run --with rdflib,pyshacl`.
- Pilot skills implement the lifecycle end to end:
  - claude-agentic: research-codebase → ubiquitous-language → tech-spec → create-plan
  - jeff: init → research → map
- **Verification**: run the pilot on a sample domain, then `scripts/ontology-check research/` passes. Then seed a deliberate violation (plan uses a `hiddenLabel`, decision missing `status`, term with no `inScheme`) and confirm each gate fails with a pointed message.

### Key Discoveries

- The ubiquitous-language table columns map almost 1:1 onto SKOS:
  - Term → `prefLabel`
  - Aliases to avoid → `hiddenLabel`
  - Source → `dct:source`
  - History → `historyNote`
- tech-spec frontmatter `chosen_approach`, `supersedes` and `amends` (`templates/tech-spec-template.md:5-12`) already has ADR shape.
- `write-artifact` is the chokepoint every frontmatter write passes through (`SKILL.md:59-87`), which makes it the natural place to run Gate 1.
- `improve-codebase-architecture/references/LANGUAGE.md` is the best hand-written vocabulary we have. It becomes scheme `arch`.
- `jeff:research` already has a propose → confirm → act flow for cross-artifact edits (`jeff/skills/research/SKILL.md:45-49`). Reuse it for glossary proposals.

## Technical Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Term vocabulary | SKOS (W3C Rec 2009) + Dublin Core Terms + PROV-O | Open, stable, and covers the cases we need: pref/alt/hidden labels, definitions, broader/narrower, cross-scheme `closeMatch` for the same word in two contexts, and history notes |
| Serialization | YAML with a shared JSON-LD `@context` (`ontology/context.jsonld`). Files use short keys (`prefLabel`, `hiddenLabel`) that the context maps to IRIs. | Agents and jeff can write it by hand. It loads into rdflib for SHACL and SPARQL with no Turtle authoring. *(user, 2026-11-29)* |
| Decision records | MADR 4.0.0 + `id`, `supersedes`, `affects` (term ids), `source` (artifact path) | Replaces five ad-hoc formats. `affects` links decisions to terms in the graph. *(user, 2026-11-29)* |
| Location | `research/glossary/`, `research/decisions/`. jeff falls back to `.jeff/` with the same schema, and `/ubiquitous-language` offers to migrate the fallback files into `research/`. | Owned by claude-agentic. jeff stays standalone. *(user, 2026-11-29)* |
| Decision ids | `YYYY-MM-DD-<slug>` rather than MADR's sequential `NNNN` | Parallel agents and branches would collide on sequential numbers |
| Scheme granularity | One file per scheme (bounded context or vocabulary), plus `research/glossary/index.yml` listing schemes and their authority | Overrides ubiquitous-language Guideline 6 ("one file"). Its real concern, rot from independent copies, is handled by having a single directory and an index. Record this override as a decision. |
| Authority order | DDD canvas > glossary scheme > chat. Canvases *write into* the scheme (`source: research/ddd/06-canvases.md#<ctx>`) instead of competing with it. | Removes the dual-authority problem and fixes the dead glob |
| Fate of `research/ubiquitous-language.md` | Becomes a human index: links to each scheme, the example dialogue, and flagged ambiguities. The term tables move to YAML. | Keeps the readable narrative and gives the data one home |
| Rules engine | SPARQL CONSTRUCT / SHACL-AF, not SWRL | SWRL needs an OWL reasoner (Java, Pellet or HermiT), which is too heavy for markdown in git. CONSTRUCT covers the rules we need: alias→drift, transitive `supersedes`, Core-context rename requires a decision. |
| Namespace IRIs | `@base` per project (repo-relative ids), methodology prefix `sci:` = `urn:x-claude-agentic:ontology#` until a public IRI exists | Avoids minting a public IRI we don't own yet |
| Contract location | `skills/ubiquitous-language/ontology/` and `skills/ubiquitous-language/scripts/ontology-check`, not repo-root `ontology/` and `scripts/` | `install.sh` only ships `skills/`, `commands/`, `agents/`; repo-root files would never reach other projects. Other skills call `~/.claude/skills/ubiquitous-language/scripts/ontology-check`. *(user, 2026-11-29; decision `2026-11-29-contract-in-hub-skill`)* |
| Gate 2 dependency | `uv run --with rdflib,pyshacl` inside `scripts/ontology-check`. Gate 2 is skipped with a notice when `uv` is absent. | Nothing installed globally, and jeff never depends on it |

## What We're NOT Doing

- Editing all ~25 hooked skills in this plan. The non-pilot hooks are listed in Phase 7 as follow-up tickets.
- SWRL, OWL reasoning, SKOS-XL, or a triple store.
- Contextive or Context Mapper export. Both are deferred; Contextive's schema is unverified.
- Making jeff depend on claude-agentic, Python, or `uv`.
- Migrating historical decisions out of old tech-specs and plans. New decisions only, plus a seed of this session's decisions.

## Implementation Approach

1. Fix existing drift first. It is cheap, ships value on its own, and becomes the Gate 2 regression fixture.
2. Land the shared contract (ontology files plus one reference doc).
3. Make ubiquitous-language the hub.
4. Thread the pilot slice through both repos.
5. Add Gate 2 last, once real data exists to validate.

Every skill edit stays thin: "load `research/glossary/index.yml`" or "emit a decision via `/write-artifact decision`". The detail lives in one reference, `skills/ubiquitous-language/references/ontology-contract.md`, which other skills link to.

## Executable Specifications (Outside-In)

No outside-in harness. n/a. Fixtures under `ontology/fixtures/` (valid and invalid examples) serve as the gate tests from Phase 2 on.

---

## Phase 1: Agents load prior work correctly and DDD vocabulary reaches the glossary

### User-Visible Capability
`researcher` and `scout` find the real DDD artifacts, and `/ubiquitous-language` actually defers to DDD canvases.

### Slicing Direction
vertical

### Changes Required
1. `agents/researcher.md:84-108` and `agents/scout.md:29-53`:
   - Replace the stale layout with `01-alignment.md`, `02-event-catalog.md`, `03-sub-domains.md`, `04-strategy.md`, `05-context-map.md`, `06-canvases.md`.
   - Add `research/glossary/`, `research/decisions/`, and `research/ubiquitous-language.md`.
2. `skills/ubiquitous-language/SKILL.md:55`: replace the glob with the explicit `research/ddd/06-canvases.md` (Ubiquitous Language section per context) and `03-sub-domains.md` ("Core vocabulary").
3. `skills/ddd/SKILL.md:83-89`: make the step numbers match the step skills, or renumber `ddd-define` and `ddd-plan` to 6 and 7. Pick one and record it as the first decision.
4. `skills/create-plan/SKILL.md:94`: point to the Technical Decisions table, not Key Discoveries.

### Success Criteria
- [x] `grep -rn "02-events.md\|03-decomposition.md\|07-canvases" agents skills` returns nothing
- [x] `grep -n "Step" skills/ddd/SKILL.md` numbering matches `grep -n "^# DDD Step" skills/ddd-*/SKILL.md`
- [ ] Manual: on a repo with `research/ddd/06-canvases.md`, `/ubiquitous-language` reports terms as "DDD-authoritative"

---

## Phase 2: The shared contract exists and Gate 1 catches malformed entries

> Paths in this phase are relative to `skills/ubiquitous-language/` (see Contract location). Fixture tests: `scripts/test-ontology-check`.

### User-Visible Capability
Any skill or person can write a glossary term or decision, and `scripts/ontology-check --gate 1` says whether it is well formed.

### Slicing Direction
horizontal. The contract is the foundation that every hook in Phases 3–7 depends on, and it is validated on its own by fixtures.

### Changes Required
1. `ontology/context.jsonld`: maps short keys to `skos:`, `dct:`, `prov:`, `sci:`.
2. `ontology/taxonomy.schema.json` (Gate 1):
   - Scheme file: `scheme`, `title`, `authority`, `concepts[]`.
   - Concept requires `id`, `prefLabel`, `definition`, `status ∈ {proposed, accepted, deprecated}`, and `source`. Optional: `altLabel`, `hiddenLabel`, `broader`, `narrower`, `related`, `closeMatch`, `exactMatch`, `scopeNote`, `example`, `decisions[]`, `isReplacedBy`, `historyNote[]`, `kind` (taxonomy: `term | actor | event | command | aggregate | policy | read-model | activity | persona | outcome | opportunity | solution | hypothesis | metric`).
   - Decision frontmatter: MADR fields, `id`, `status ∈ {proposed, accepted, rejected, deprecated, superseded}`, `date`, `decision-makers`, `supersedes[]`, `affects[]`, `source`.
3. `ontology/methodology.ttl`: `sci:` classes for the DDD, Patton, Torres, Klein and Decision node types and their relations (from the audit's §4 node and relation lists).
4. `ontology/fixtures/{valid,invalid}/…`: include the Phase 1 drift cases as invalid fixtures.
5. `scripts/ontology-check`: Gate 1 uses `python3 -I` with a stdlib-only YAML subset, or `uv run --with jsonschema,pyyaml` if present. Decide during implementation and prefer zero dependencies.
6. `skills/ubiquitous-language/references/ontology-contract.md`: the single human doc. It covers file layout, field meanings with SKOS mapping, the authority order, the jeff fallback, and how to emit a decision.
7. ~~`glossary-scheme.md`~~ (dropped: ubiquitous-language owns scheme YAML and edits it in place) and `skills/write-artifact/templates/decision.md`, plus rows in `SKILL.md:38` and `references/api.md:114-126`. write-artifact runs Gate 1 after writing these kinds.
8. Seed `research/decisions/` in claude-agentic with this session's decisions (format, MADR, location, ids, authority order, ddd numbering) as dogfood.

### Success Criteria
- [x] `scripts/ontology-check --gate 1 ontology/fixtures/valid` exits 0
- [x] `scripts/ontology-check --gate 1 ontology/fixtures/invalid` exits non-zero and names the file and field for each fixture
- [x] `scripts/ontology-check --gate 1 research/decisions` exits 0 on the seeded decisions
- [ ] Manual: `ontology-contract.md` reads standalone, so a skill author can emit a valid term without opening the schema

---

## Phase 3: `/ubiquitous-language` builds the knowledge graph and records naming decisions

### User-Visible Capability
Running `/ubiquitous-language billing` writes `research/glossary/billing.yml`. Each Brief-then-Ask resolution becomes a decision in `research/decisions/` linked through `affects`.

### Slicing Direction
vertical

### Changes Required
- `skills/ubiquitous-language/SKILL.md`:
  - **Step 1**: load `index.yml` plus schemes, DDD canvases (as fixed in Phase 1), and any `.jeff/glossary/` (offer migration).
  - **Step 2**: classification is unchanged.
  - **Step 3**: each resolution → decision record.
  - **Step 4**: write YAML schemes plus the `research/ubiquitous-language.md` human index. Cross-context same-word cases → two concepts with `closeMatch`.
  - **Step 5**: run Gate 1.
- `grill-me`: point `pending_glossary_updates` (`:131,152`) and Grill Outcomes (`:150`) at the hub and at decision emission. Done 2026-12-06: loads the YAML glossary and decisions, records user-picked decisions via write-artifact, hands drift rows to the hub (see `research/2026-12-06-skill-builder-grill-me.md`).
- `improve-codebase-architecture`: publish `references/LANGUAGE.md` terms as scheme `arch` (shipped reference, not per project). Rejection docs (`:151`) → decisions with `status: rejected`. Done 2026-12-12: `glossary/arch.yml` ships with the skill, rejections and grill choices go through write-artifact, the ticket goes through /linear, and the loop offers the next candidate (see `research/2026-12-06-skill-builder-improve-codebase-architecture.md`).

### Success Criteria
- [x] On a sample conversation with one ambiguity and one synonymy, the run produces 1 scheme file, 2 decisions, and Gate 1 passes (evals: first-run, 4 decisions)
- [x] Re-run is additive: existing concepts are preserved, `historyNote` is appended, and nothing is deleted (evals: rerun-existing-yaml)
- [ ] Manual: the human index reads like the old file

---

## Phase 4: The claude-agentic pilot slice uses and feeds the graph

### User-Visible Capability
Research surfaces candidate terms, tech-spec and create-plan use canonical names, and each approach pick becomes a linked decision.

### Slicing Direction
vertical

### Changes Required
- **research-codebase**: add a terminology-scout pass in Step 3 (`:48-75`), and a "Terminology observed" template section (`templates/research-doc-template.md:79`) listing terms as `proposed` with code locations. Offer `/ubiquitous-language` at the end. Done 2026-12-12: terminology worker plus main-agent matching, Terminology observed section, write-artifact output under `research/`, one closing question for the handoff (see `research/2026-12-12-skill-builder-research-codebase.md`).
- **tech-spec**:
  - Step 1 (`:66-74`) and `references/candidate-generation.md:24-39`: load the glossary.
  - Components (`:169`): flag new nouns.
  - Step 8 (`:207-227`): emit a MADR decision for the chosen approach (Considered Options = candidate approaches), and set the spec's frontmatter `decision:` to its id. Add "Terms introduced/changed" (`templates/tech-spec-template.md:115`).
  - Done 2026-12-15: priors loaded inline in Step 1 (supersede/amend question moved there), candidates checked against accepted decisions, spec and decision written through write-artifact and linked both ways, old decision superseded with the old spec, Terms rows offered to `/ubiquitous-language`; linear-ticket-status-sync gained a `tech-spec` stage (see `research/2026-12-12-skill-builder-tech-spec.md`).
- **create-plan**: load the glossary (`:56`). Add a Decision ID column to the Technical Decisions table (`templates/plan-template.md:17-20`). Durable choices are emitted as decisions; ephemeral ones stay table-only.
  - Done 2026-12-16: priors (glossary, decisions, the ticket's tech spec and research doc) loaded inline in Step 1; an approved spec's approach and decision are inherited, not re-asked; contradictions with accepted records get keep-or-supersede; Technical Decisions gains a Decision ID column; durable rows confirmed in one multi-select become accepted records via write-artifact (`source` = plan path, Gate 1); the plan itself goes through write-artifact's `plan` template with `tech_spec`, `research_doc`, `decisions`; Terms introduced/changed offered to `/ubiquitous-language` (see `research/2026-12-15-skill-builder-create-plan.md`).

### Success Criteria
- [x] Gate 1 passes on all files produced by the pilot run (2026-12-16, unattended scratch-repo run: 1 scheme, 1 index, 6 decisions)
- [x] `grep -rn "decision:" research/*techspec*` resolves to an existing `research/decisions/*.md`
- [ ] Manual: on a ticket, research → `/ubiquitous-language` → tech-spec → create-plan produces names that match the glossary, with no prompting

---

## Phase 5: jeff improves on Patton's own plugin, and writes terms and decisions with no tooling

Rewritten 2026-12-26 with the user's approval. The goal widened from "jeff writes a glossary" to "improve all of jeff with the good ideas in Jeff Patton's Story Mapping plugin". The glossary and decision work is now one part of it.

### User-Visible Capability
Someone can take a product from a rough problem to a shipped release and back again in jeff: frame it, map it, slice it by outcome, test the risky parts, hand it to engineering, then record what the release taught them. Each step starts from what `.jeff/` already knows, separates facts from assumptions, and leaves glossary terms and decisions behind that are valid by hand.

### Constraints
- **Ideas only.** Patton's plugin (https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/) is CC BY-NC 4.0 and jeff is MIT. Everything is written in our own words, with credit in the README. No text, templates, images or jokes are copied.
- jeff stays Markdown only: no scripts, no Python, no telemetry, no visual boards.
- `/jeff:learn` is the only new skill.

### Slicing Direction
vertical

### Decisions

| Decision | Why |
|---|---|
| The map becomes nested headings (activity → step → story) instead of tables | Tables can't hold steps, options, or notes on a story |
| A story carries its release (`· R1`, `· Later`); a release carries its goal and its walking skeleton | One place to change each fact |
| Walking skeleton = the first thing built inside a release, not the MVP | That is what the term means; the old use hid the question of what the release is for |
| Old table maps stay readable by `bdd`, `issues` and `/pm-synthesize`; `map` offers to convert | Existing `.jeff/` projects keep working |
| Parked questions in `.jeff/QUESTIONS.md`; assumptions in `HYPOTHESES.md`; today's journey in `.jeff/research/JOURNEY.md`; release results in `.jeff/LEARNINGS.md` | Each has one home and one owner skill |

### Changes Required (in `../jeff/`, branch `patton-ideas`)
1. **Shared rules** (`skills/help/references/working-rules.md`, with a short version in each SKILL.md): facts vs assumptions, suggest then correct, park questions, show knock-on changes.
2. **init**: new templates (QUESTIONS, LEARNINGS, JOURNEY, glossary), the pointer to `research/glossary/` when it exists, O-ids in `OPPORTUNITIES.md`, `Opportunity:` / `Decision:` fields in `HYPOTHESES.md`, `references/ontology-format.md`. Reinit adds only what's missing.
3. **map**: stages frame → backbone → stories → releases; new format; conversion from the old one; personas and activities become concepts; release cuts become decisions.
4. **bdd**, **issues**: read both formats; "goes wrong" notes become criteria; measurement tasks; issues carry user, activity, outcome and open assumptions, and link back to the map.
5. **hypothesis**: five-question confidence check, ranking by confidence and cost, a decision agreed before the test.
6. **opportunity**: start from a problem alone, user outcome apart from business impact, a non-software option, side-by-side comparison.
7. **research**: `journey` mode; verbatim terms become `proposed` concepts through propose → confirm.
8. **learn** (new) and **help** (reads `.jeff/`, says where you are and what's next).
9. README, AGENTS.md, `install.sh` text, plugin manifests, version 0.4.0.

In claude-agentic: `/pm-synthesize` reads both map formats.

Found while testing (2026-12-26): jeff's `commands/<name>.md` wrappers had the same names as the skills, so `/jeff:<name>` loaded the wrapper and never the skill's instructions. The wrappers are removed; Claude Code exposes each skill as `/jeff:<name>` by itself.

### Success Criteria
Checked 2026-12-26 with unattended runs in scratch projects, answers supplied up front. All nine skills were run (`/jeff:issues` as a dry run only), plus a five-message `/jeff:map` conversation with a scripted user. Not covered: creating real GitHub issues, and the multiple-choice prompts.
- [x] In a scratch project with no `research/`, `/jeff:init` → `/jeff:research interview` → `/jeff:map` produces a new-format map, `.jeff/glossary/discovery.yml` with concepts and ≥1 decision, and `ontology-check --gate 1 .jeff` passes
- [x] The same flow with `research/glossary/` present writes there instead
- [x] `/jeff:bdd` on an old table map gives tasks with the right releases, and leaves the map unchanged
- [x] `/jeff:learn` on a shipped release writes `LEARNINGS.md` and proposes, not makes, changes to the map
- [x] No jeff skill refers to scripts or Python, or calls the walking skeleton the MVP (except where it explains old maps)
- [x] `install.sh --cursor --local` produces a rule for every skill, `learn` included
- [ ] Manual: the user runs one real mapping session and is happy with it

---

## Phase 6: Gate 2 (SHACL shapes and SPARQL claims) guards plans and critiques

### User-Visible Capability
`/validate-plan` and `/critique` report data-backed violations, e.g. "plan uses `order`, a hiddenLabel of `billing/purchase-request`" or "decision supersedes a missing id".

### Slicing Direction
vertical

### Changes Required
- `ontology/shapes.ttl`:
  - exactly one `prefLabel` per concept per scheme
  - `definition` required
  - `inScheme` required
  - pref/alt/hidden labels disjoint
  - no `broader` cycles
  - every `affects` and `supersedes` target exists
  - jeff: Hypothesis → Opportunity link required
- `ontology/queries/`:
  - `hidden-label-used.rq`: runs over artifact text tokens supplied by the script
  - `deprecated-term-used.rq`
  - `orphan-decision.rq`
  - `rules/supersedes-transitive.rq` (CONSTRUCT)
  - `rules/core-rename-needs-decision.rq` (CONSTRUCT + ASK)
- `scripts/ontology-check --gate 2`: `uv run --with rdflib,pyshacl`. Loads YAML through `context.jsonld`, runs SHACL, then the SPARQL checks. Skips with a notice when `uv` is absent.
- **validate-plan**: add a terminology-drift check (`:41-43,71-78`).
- **critique**: load the glossary in Step 3 (`:59-61`), and back P02, P16 and P19 findings with Gate 2 output.

### Success Criteria
- [ ] `scripts/ontology-check --gate 2 ontology/fixtures/valid` exits 0, and each invalid fixture fails with its intended shape or query named
- [ ] A seeded plan using a hiddenLabel is flagged by `/validate-plan`
- [ ] Manual: `/critique` on a file with a deprecated term cites the decision that deprecated it

---

## Phase 7: Rollout of the remaining hooks (follow-up tickets, not this plan)

One ticket per group from the audit's integration map:

- DDD discover→define emit concepts and decisions (#9)
- validate/qa/developer/architect agents (#11)
- pm-synthesize, improve-issue, analyze-project, describe-pr, qa, replatform-hanami (#12)
- babysit-pr and qrspi gate answers → decisions (#13)
- jeff opportunity, hypothesis, bdd, issues (J4–J6)
- linear-ticket-status-sync artifact map row for glossary and decisions

## Testing Strategy

- Fixtures in `ontology/fixtures/` are the unit tests for both gates. Each invalid fixture targets exactly one rule.
- The dogfood regression is the Phase 1 drift cases, encoded as invalid fixtures.
- For end to end, run the pilot slice on one sample domain in a scratch repo and keep its output as `ontology/fixtures/e2e/`.

## Migration Notes

- `research/ubiquitous-language.md` in existing projects: on first run, the hub converts the tables into `research/glossary/<scope>.yml` (scope heading → scheme), keeps History as `historyNote`, and rewrites the file as the human index. This is one-time and confirmed with the user before running.
- Existing `.jeff/` projects: `/jeff:init` on an initialized project only adds the missing glossary and decisions scaffolding.

## References

- Research and audit: `research/2026-11-29-skill-builder-ontology-lifecycle.md`
- SKOS Reference: https://www.w3.org/TR/skos-reference/
- MADR 4.0.0: https://adr.github.io/madr/
- Hub skill: `skills/ubiquitous-language/SKILL.md`
- Vocabulary model: `skills/improve-codebase-architecture/references/LANGUAGE.md`
