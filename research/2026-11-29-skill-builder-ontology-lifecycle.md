---
date: 2026-11-29
topic: Ontology / glossary lifecycle across claude-agentic and jeff skills
kind: research
status: decided — see plans/2026-11-29-ontology-lifecycle.md
repositories: [scidept/claude-agentic, scidept/jeff]
---

# Skill Research: ontology lifecycle (identify → build → decide → use)

> **Superseded in part by `plans/2026-11-29-ontology-lifecycle.md`.** Where the two disagree, the plan wins: decision ids are `YYYY-MM-DD-<slug>` (not `0001-<slug>`), the glossary lives in `research/glossary/` (not a root `glossary/`), the write-artifact template is `glossary-scheme`, tech-spec emits a separate decision record, and the contract and checker ship inside `skills/ubiquitous-language/` (`ontology/`, `scripts/ontology-check`, `references/ontology-contract.md`).

## Goal

Run one lifecycle through our skills. Skills **identify** terms and concepts and **build** them into a glossary or ontology. They **record the decisions** that shape it, and other skills **use** it as a guardrail. Where possible, use open standards rather than inventing our own.

The frame comes from the "Tools inform the guardrails" slide. The ontology has three layers, and each validation gate reads one of them:

| Layer | What it holds here | Gate | Question the gate answers | Concrete tool |
|---|---|---|---|---|
| **Taxonomy** | Controlled vocabularies (enums): term status, DDD building-block kinds, OST node kinds, hypothesis status, decision status | **Gate 1**: Pydantic / JSON Schema | Is the artifact or call well formed? | JSON Schema over glossary YAML and artifact frontmatter. Pydantic if a Python script owns it. |
| **Ontology** | Classes and relations: SKOS Concept/Scheme, plus our methodology classes (BoundedContext, Aggregate, DomainEvent, Activity, Opportunity, Hypothesis, Decision) | **Gate 2**: SHACL | Does the data fit the shape? | `pyshacl` with shapes in `ontology/shapes.ttl` |
| **Knowledge graph** | Instances: this project's terms, decisions, and links to the artifacts that produced them (PROV) | **Gate 2**: SPARQL | Is the claim true? | SPARQL ASK/SELECT, e.g. "does this plan use a deprecated term?" |
| **Rules** | Policy over classes and relations | **SWRL** | What does policy allow? | Recommend **SHACL-AF rules or SPARQL CONSTRUCT** instead of SWRL. SWRL needs an OWL reasoner (Pellet or HermiT through Java or owlready2), which is heavy for a markdown-in-git repo. |

Example rules for that last row: "an altLabel used in a plan implies drift", "`supersedes` is transitive", "a term in a Core context requires a decision record before it is renamed".

## Findings

### 1. Today's state

- **Hub exists, but it is narrow.** `ubiquitous-language` keeps `research/ubiquitous-language.md`, a single file scoped by heading. Its columns already map almost 1:1 onto SKOS:
  - Term → `prefLabel`
  - Aliases to avoid → `hiddenLabel`
  - Definition → `definition`
  - Source → `dct:source` / `prov:wasDerivedFrom`
  - History → `historyNote`
  - Flagged ambiguities → `changeNote` / `editorialNote`
  - Relationships → `related`, or the typed relations below
- **Only two consumers today:**
  - `grill-me` reads the glossary, tracks `pending_glossary_updates`, and hands off drift (`skills/grill-me/SKILL.md:70-84,131,152`).
  - `improve-codebase-architecture` uses it for naming (`SKILL.md:61,150`). It also has its own separate architecture vocabulary (`references/LANGUAGE.md`), which is a second, unlinked scheme.
- **`critique` names the principles but doesn't check them against data.** P02, P16 and P19 are about domain language (`skills/critique/references/principles.md:23,106,121`), but critique never loads the glossary.
- **DDD skills generate the richest vocabulary but don't emit it as terms.**
  - `ddd-decompose` records "core vocabulary" per context and the placement rationale (`SKILL.md:49,78`).
  - `ddd-define` writes a "Ubiquitous Language" canvas section (`SKILL.md:56`).
  - `ddd-connect` picks integration patterns, which is a decision (`SKILL.md:45`).
  - `ddd-strategize` classifies contexts, also a decision (`SKILL.md:44`).
  - All of this stays in prose inside `research/ddd/0N-*.md`.
- **jeff has no glossary or decision log.** Its frameworks already define a typed ontology with informal IDs (O#, H#, T#, P#):
  - Patton: Persona, Activity, Story, Release
  - Torres: Outcome, Opportunity, Solution, Assumption, Experiment
  - Klein: Hypothesis, Metric, Threshold, ValidationMethod, Status, Decision
  - Research: Participant, Quote, Insight
- **Decisions are recorded in five unlinked formats:**
  - tech-spec frontmatter `chosen_approach/supersedes/amends`
  - create-plan "Technical Decisions" table
  - research-codebase "Key Design Decisions"
  - grill-me "Grill Outcomes"
  - `research/*-arch-rejected-*.md`
  - Nothing is recorded at all for babysit-pr gates, qrspi gate answers, or replatform mappings. No skill creates an ADR directory, and `improve-codebase-architecture` says that is deliberate (`SKILL.md:66`).

### 2. Dogfood: drift already inside our own skills

These are the bugs a Gate 1 or Gate 2 check would catch. Each is good test data for the pilot.

| Drift | Evidence |
|---|---|
| **Dead hook:** ubiquitous-language "defer to DDD" never fires. It globs `*bounded-context*`, `*aggregate*` and `*glossary*`, but DDD writes `01-alignment.md` … `06-canvases.md`. | `skills/ubiquitous-language/SKILL.md:55` vs `skills/ddd-define/SKILL.md:74` |
| DDD step numbering disagrees. The orchestrator says Define=6 and Plan=7; the step skills say 7 and 8, and no step is numbered 6. | `skills/ddd/SKILL.md:83,89` vs `skills/ddd-define/SKILL.md:9`, `skills/ddd-plan/SKILL.md:9` |
| Stale artifact layout in the agents most skills use to load prior work. They list `02-events.md`, `03-decomposition.md` and `07-canvases/`, and have no glossary entry. | `agents/researcher.md:89-94`, `agents/scout.md:34-39` |
| create-plan says decisions go in "Key Discoveries", but the template and line 131 say the "Technical Decisions" table. | `skills/create-plan/SKILL.md:94` vs `:131`, `templates/plan-template.md:17` |
| tech-spec frontmatter has no `kind:`, and research-codebase uses ISO timestamps where write-artifact uses `YYYY-MM-DD`. | write-artifact `references/api.md:35-43` |
| jeff templates lack fields their skills require: no O-id in OPPORTUNITIES, and no Decision or Opportunity-id in HYPOTHESES. | `jeff/skills/hypothesis/SKILL.md:47,61` vs `jeff/skills/init/templates/HYPOTHESES.md:10-23` |

### 3. Open standards: what we'd adopt

- **SKOS** (W3C Rec 2009) for terms:
  - One `ConceptScheme` per bounded context, or per vocabulary (architecture vocabulary, jeff methodology).
  - Same word with two meanings = two concepts in different schemes, linked by `closeMatch`/`relatedMatch`. That is exactly the ubiquitous-language "two scopes overlap" case.
- **Dublin Core Terms** (`created`, `source`, `replaces`, `isReplacedBy`) and **PROV-O** (`wasDerivedFrom`, `wasGeneratedBy`) for provenance and supersession.
- **MADR 4.0.0** (2024-09-17) for decision records.
  - Fields: status, date, decision-makers, consulted, informed, Context, Drivers, Considered Options, Outcome, Consequences, Confirmation.
  - Extend it with `id`, `supersedes`, and `affects` (term IRIs).
  - tech-spec's frontmatter already overlaps it heavily (`chosen_approach` ≈ Outcome, `supersedes`/`amends`).
- **JSON-LD `@context`** over YAML, so the files load into rdflib for SHACL and SPARQL without anyone hand-writing Turtle.
- **Not adopting:**
  - SKOS-XL: too heavy to hand-edit.
  - EXPO (stale OWL) and schema.org `Action` (too generic) for hypotheses; jeff's own model is better.
  - Context Mapper CML: a DSL, so a possible export target, not storage.
  - Contextive export: deferred. Its schema could not be verified because the docs returned 404.

### 4. Constraints that shape the design

1. **jeff stands alone.** It is a published plugin with no Python and no build step, and it also ships as Cursor rules. Whatever jeff writes has to be valid when written by hand. It can't depend on claude-agentic skills or scripts. Gates are optional add-ons that run where the claude-agentic tooling exists.
2. **One canonical vocabulary per project.** `.jeff/GLOSSARY.md` plus `research/ubiquitous-language.md` would be the rot that ubiquitous-language Guideline 6 warns about. Pick one canonical location; the other gets a pointer.
3. **Read cost.** About 20 hooks will load the glossary, so it must be cheap to read (grep-able, sectioned by scheme) and hard to corrupt.
4. **Authority order has to be explicit.** Today DDD canvases outrank the glossary. If the glossary becomes the knowledge graph, then canvases *generate* terms into it (`prov:wasDerivedFrom` the canvas) instead of competing with it.
5. **Two layers, kept apart.**
   - The **methodology ontology** is shipped with the skills and changes rarely: DDD classes, Patton/Torres/Klein classes, Decision, and our architecture vocabulary.
   - The **project knowledge graph** lives in each target repo and changes constantly: the terms and decisions themselves.
   - Don't let the second balloon the first.
6. **`python3` is available (3.13 via mise), but `rdflib` and `pyshacl` are not installed.** Gate 2 needs a declared dependency, e.g. `uv run --with pyshacl` in a script.

## Integration map

Hooks ranked by leverage. "Pilot" marks the proposed first slice.

### claude-agentic

| # | Skill / agent | Stage | Hook | Gate |
|---|---|---|---|---|
| 1 | **researcher**, **scout** agents | USE | Fix the DDD layout, add the glossary and decisions paths, and add a "Terminology observed" output block in code mode (`agents/researcher.md:36-59,84-108`, `agents/scout.md:29-53`). *Biggest lever: most skills load prior work through these.* **Pilot** | — |
| 2 | **ubiquitous-language** (hub) | BUILD, DECIDE | Emit SKOS-shaped entries. Fix the DDD glob (`:55`). Record each Brief-then-Ask resolution as a decision linked to the term (`:69-78`). Own the shared contract reference. **Pilot** | 1, 2 |
| 3 | **write-artifact** | BUILD (chokepoint) | Add `glossary-term` and `decision` templates (`SKILL.md:38`, `references/api.md:114-126`). Every artifact write runs Gate 1 here, because it is the one place all frontmatter passes through. | 1 |
| 4 | **research-codebase** | IDENTIFY | A terminology-scout pass in Step 3 (`:48-75`) and a "Terminology observed" template section (`templates/research-doc-template.md:79`). **Pilot** | — |
| 5 | **tech-spec** | USE, IDENTIFY, DECIDE | Load the glossary in Step 1 (`:66-74`). Flag new nouns in Components (`:169`). Map the spec's frontmatter onto MADR fields so the spec *is* the decision record. Add "Terms introduced/changed" (`templates/tech-spec-template.md:115`). **Pilot** | 1, 2 |
| 6 | **create-plan / iterate-plan** | USE, DECIDE | Load the glossary (`create-plan:56`, `iterate-plan:62`). Fix the Key Discoveries vs Technical Decisions conflict. Decision rows link to decision IDs. **Pilot** (create-plan) | 2 (SPARQL: deprecated terms in plan) |
| 7 | **critique** | USE | Load the glossary in Step 3 (`:59-61`). P02, P16 and P19 become data-backed: "`order` is a hiddenLabel of Purchase Request". | 2 |
| 8 | **grill-me** | DECIDE | Grill Outcomes → decision records. `pending_glossary_updates` → hub (`:131,150-153`). | — |
| 9 | **ddd-discover → ddd-define** | IDENTIFY, BUILD, DECIDE | Event, command and actor IDs become concepts in each context's scheme. Decompose placement rationale (`:78`), strategize classification (`:44`), and connect pattern choice (`:45`) each become decision records. The define canvas "Ubiquitous Language" (`:56`) writes into the graph. | 1, 2 |
| 10 | **improve-codebase-architecture** | USE | Publish `references/LANGUAGE.md` as its own scheme (`arch:`). Rejection docs (`:151`) become decisions with `status: rejected`. | — |
| 11 | **validate-plan**, **qa-engineer**, **developer**, **architect** | USE | Add a terminology-drift check (`validate-plan:41-43,71-78`). Pass the glossary path to the delegated agents. | 2 (SPARQL) |
| 12 | **pm-synthesize**, **improve-issue**, **analyze-project**, **describe-pr**, **qa**, **replatform-hanami** | USE, IDENTIFY | Read the glossary where they already read DDD (`pm-synthesize:35-48,99`). replatform's mapping doc (`:59-67`) is a decision source. | — |
| 13 | **babysit-pr**, **qrspi** | DECIDE | Gate answers to AskUserQuestion are lost today. Append them as lightweight decisions (status `accepted`, no options section). | — |

### jeff (hand-valid, no tooling dependency)

| # | Skill | Stage | Hook |
|---|---|---|---|
| J1 | **init** | BUILD | Scaffold the glossary and decision log, either in `.jeff/` or as a pointer to the canonical location (`skills/init/SKILL.md:32-40`). Add the missing O-id, H→O link, and Decision fields to the templates. **Pilot** |
| J2 | **research** | IDENTIFY | Verbatim quotes are the best source of user-language synonyms (`:29-33`). Propose → confirm → record, the same as its existing link-back flow (`:45-49`). **Pilot** |
| J3 | **map** | IDENTIFY, DECIDE | Persona and Activities become terms (`:33`). The skeleton cut line and Release 1 gate become decisions (`:34-35,39`). **Pilot** |
| J4 | **opportunity** | IDENTIFY, DECIDE | Outcome, Metric and Opportunity become terms (`:24-34`). The solution pick becomes a decision (`:38-40`). |
| J5 | **hypothesis** | DECIDE | Persevere/pivot/kill is already a decision; give it an ID and link it to its H-id and O-id (`:44-50`). |
| J6 | **bdd**, **issues** | USE | Titles and acceptance criteria use canonical terms (`bdd:35`, `issues:34`). |
| J7 | **help**, README, AGENTS.md | — | List the new artifacts. |

## Proposed shape (pending the decisions below)

```
<project>/
  glossary/                     # the knowledge graph (instances)
    <scheme>.yml                # one SKOS ConceptScheme per bounded context / vocabulary
  decisions/                    # MADR 4.0 + id/supersedes/affects
    0001-<slug>.md
claude-agentic/
  ontology/                     # the methodology ontology (shipped, rarely changes)
    context.jsonld              # JSON-LD @context: skos, dct, prov, sci:
    methodology.ttl             # sci:BoundedContext, sci:Activity, sci:Hypothesis, sci:Decision …
    taxonomy.schema.json        # Gate 1: enums + required fields
    shapes.ttl                  # Gate 2: SHACL shapes
    queries/*.rq                # Gate 2: SPARQL ASK checks; CONSTRUCT rules in place of SWRL
  scripts/ontology-check        # uv run --with pyshacl,rdflib; used by write-artifact / validate-plan / critique
```

Sample term:

```yaml
- id: billing/purchase-request
  prefLabel: Purchase Request
  altLabel: []
  hiddenLabel: [order]            # avoid
  definition: A buyer organization's request to purchase items, prior to approval.
  scopeNote: Distinct from fulfillment/shipment.
  broader: billing/request
  closeMatch: [fulfillment/order]
  status: accepted                # taxonomy: proposed | accepted | deprecated
  source: research/ddd/06-canvases.md#billing
  decisions: [decisions/0007]
  created: 2026-11-29
```

## Decisions taken 2026-11-29

| # | Question | Choice |
|---|---|---|
| 1 | Scope of "decisions" | **All decisions**, as MADR 4.0 records extended with `id`/`supersedes`/`affects`. These replace the five unlinked formats. |
| 2 | Authoring format | **SKOS-shaped YAML with a JSON-LD `@context`**, loadable as RDF |
| 3 | Canonical location | **`research/glossary/` + `research/decisions/`**, owned by claude-agentic. jeff uses them when present and falls back to `.jeff/glossary/` + `.jeff/decisions/` with the same schema. |
| 4 | Next step | **Plan only, no edits yet.** See `plans/2026-11-29-ontology-lifecycle.md` |

## Open decisions (as originally posed)

1. **Scope of "decisions"**: vocabulary/ontology decisions only, or a general decision log across all skills (MADR)?
2. **Authoring format**: SKOS-shaped YAML with a JSON-LD context (RDF-loadable, so it can feed the SHACL/SPARQL gates), or markdown tables with SKOS-mapped columns (today's shape, readable, but needs a parser before any gate)?
3. **Canonical location**: `glossary/` + `decisions/` at the project root (shared by jeff and claude-agentic), or keep `research/ubiquitous-language.md` and point `.jeff/` at it?
4. **Gate depth for round 1**: Gate 1 only (JSON Schema, zero new deps), or Gate 1 + Gate 2 (SHACL/SPARQL via `uv run`)? SWRL is deferred in either case, with CONSTRUCT rules if needed.
5. **Pilot slice**: researcher/scout fix + ubiquitous-language hub + write-artifact templates + research-codebase → tech-spec → create-plan; jeff init → research → map. Then expand.

## Similar skills / patterns to borrow

- `ubiquitous-language`: Brief-then-Ask conflict resolution, append-only History, and the Source column → provenance.
- `jeff:research`: propose → confirm → act on cross-artifact edits.
- `tech-spec`: `supersedes` / `amends` frontmatter is already ADR-shaped.
- `write-artifact`: an auto-injected frontmatter chokepoint, the natural place for Gate 1.
- `improve-codebase-architecture/references/LANGUAGE.md`: the best existing hand-written vocabulary (terms, Avoid, Relationships, Rejected framings). It is a model for a scheme file.

## Sources

- SKOS Reference: https://www.w3.org/TR/skos-reference/
- MADR 4.0.0: https://adr.github.io/madr/
- schema.org DefinedTerm / DefinedTermSet: https://schema.org/DefinedTerm
- Context Mapper language reference: https://contextmapper.org/docs/language-reference/
- pyshacl: https://pypi.org/project/pyshacl/
