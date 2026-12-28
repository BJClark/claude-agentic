# Ontology contract: glossary and decision records

The one place that says how skills write terms and decisions. Other skills link here instead of restating it.

## Contents

1. [Layout](#layout)
2. [Authority order](#authority-order)
3. [Scheme files](#scheme-files)
4. [Concept fields](#concept-fields)
5. [The index](#the-index)
6. [Decision records](#decision-records)
7. [YAML rules](#yaml-rules)
8. [Checking files (Gate 1)](#checking-files-gate-1)
9. [How other skills hook in](#how-other-skills-hook-in)

## Layout

```
research/
  ubiquitous-language.md        # human index: links, generated term table, example dialogue, ambiguities
  glossary/
    index.yml                   # which schemes exist and their authority
    <scheme>.yml                # one SKOS ConceptScheme per bounded context or vocabulary
  decisions/
    YYYY-MM-DD-<slug>.md        # one MADR 4.0 record per decision
```

jeff projects without `research/` use `.jeff/glossary/` and `.jeff/decisions/` with the same formats. When both exist, `research/` is canonical and `/ubiquitous-language` offers to move the `.jeff/` files there.

## Authority order

When two sources disagree about a term, the higher one wins:

1. **DDD canvases** (`research/ddd/06-canvases.md`, Ubiquitous Language sections; `03-sub-domains.md`, Core vocabulary). Canvas terms are written *into* a scheme with `authority: ddd` and `source:` pointing at the canvas section. They are never redefined from chat.
2. **Glossary and discovery schemes** (`authority: glossary` or `discovery`).
3. **Conversation.** Chat usage that conflicts with a scheme is drift, and `/ubiquitous-language` asks about it.

`authority: reference` marks a vocabulary shipped with a skill (for example the architecture vocabulary in improve-codebase-architecture). Project schemes don't use it.

## Scheme files

One file per bounded context or vocabulary, named after the scheme: `research/glossary/billing.yml`.

```yaml
scheme: billing                     # slug; every concept id starts with "billing/"
title: Billing
authority: ddd                      # ddd | glossary | discovery | reference
source: research/ddd/06-canvases.md#billing   # optional
created: 2026-11-29                 # optional
concepts:
  - id: billing/purchase-request
    prefLabel: Purchase Request
    hiddenLabel: [order]            # words to avoid for this concept
    definition: A buyer organization's request to purchase items, prior to approval.
    status: accepted
    source: research/ddd/06-canvases.md#billing
```

The same word with two meanings in two contexts is two concepts, one per scheme, linked with `closeMatch`. Don't merge them.

## Concept fields

Required: `id`, `prefLabel`, `definition`, `status`, `source`. Unknown fields are errors, so typos surface.

| Field | SKOS / standard | Meaning |
|---|---|---|
| `id` | the concept IRI | `<scheme>/<slug>`, lowercase kebab-case. Never reuse an id for a different meaning. |
| `prefLabel` | `skos:prefLabel` | The canonical term. Exactly one. |
| `altLabel` | `skos:altLabel` | Acceptable synonyms (abbreviations, accepted variants). |
| `hiddenLabel` | `skos:hiddenLabel` | Words to avoid ("Aliases to avoid"). Using one in an artifact is drift. |
| `definition` | `skos:definition` | One sentence on what it **is**, not what it does. |
| `scopeNote` | `skos:scopeNote` | Where the term applies and where it doesn't. |
| `example` | `skos:example` | A sentence using the term correctly. |
| `kind` | `sci:kind` | `term`, `actor`, `event`, `command`, `aggregate`, `policy`, `read-model`, `activity`, `persona`, `outcome`, `opportunity`, `solution`, `hypothesis`, `metric`. Defaults to `term`. |
| `status` | `sci:status` | `proposed` (seen, not confirmed), `accepted`, `deprecated` (keep it, point `isReplacedBy` at the successor). |
| `source` | `prov:wasDerivedFrom` | The artifact the term came from: a repo-relative path, optionally with `#section`, or `conversation`. |
| `broader` / `narrower` | `skos:broader` / `skos:narrower` | Generalization. `broader` is a single id; `narrower` is a list. |
| `related` | `skos:related` | Associated concepts in any scheme. |
| `closeMatch` / `exactMatch` | `skos:closeMatch` / `skos:exactMatch` | The same idea in another scheme. |
| `isReplacedBy` | `dct:isReplacedBy` | Successor of a deprecated concept. |
| `decisions` | `sci:decidedBy` | Ids of decision records that settled this concept. |
| `historyNote` | `skos:historyNote` | Append-only list of strings, oldest first: `"2026-11-29: split account into Customer and User (decision 2026-11-29-split-account)"`. Quote each entry. |
| `editorialNote` | `skos:editorialNote` | Notes for maintainers. |
| `created` | `dct:created` | `YYYY-MM-DD`. |

Never delete a concept. Deprecate it and point `isReplacedBy` at its successor.

## The index

`research/glossary/index.yml` lists every scheme so a reader can load the glossary in one read:

```yaml
schemes:
  - scheme: billing
    file: billing.yml
    title: Billing
    authority: ddd
```

Update it whenever a scheme file is added. Gate 1 fails a scheme file that its directory's `index.yml` doesn't list, and an index entry whose file doesn't exist, because skills only find schemes through the index.

## Decision records

One markdown file per decision, in MADR 4.0 shape, at `research/decisions/YYYY-MM-DD-<slug>.md`. The `id` equals the file name without `.md`. Date-based ids instead of MADR's `0001` numbers keep parallel branches and agents from colliding.

```markdown
---
id: 2026-11-29-adopt-purchase-request
kind: decision
title: Use "Purchase Request" for the pre-approval buyer request in Billing
status: accepted                    # proposed | accepted | rejected | deprecated | superseded
date: 2026-11-29
decision-makers: [user]             # optional
consulted: []                       # optional
informed: []                        # optional
supersedes: []                      # ids of decisions this one replaces (mark those superseded)
affects: [billing/purchase-request] # concept ids this decision settles
source: research/2026-11-29-billing-techspec.md   # the artifact where it was made
---

# Use "Purchase Request" for the pre-approval buyer request in Billing

## Context and Problem Statement
## Decision Drivers                 (optional)
## Considered Options               (optional)
## Decision Outcome
### Consequences                    (optional)
### Confirmation                    (optional)
## Pros and Cons of the Options     (optional)
## More Information                 (optional)
```

Required: `id`, `kind: decision`, `title`, `status`, `date`, and the two sections **Context and Problem Statement** and **Decision Outcome**. A gate answer (a choice the user made in an AskUserQuestion) can be a lightweight record with only those two sections.

**What counts as a decision.** Choices a later reader would otherwise re-litigate: naming and term splits, the chosen approach in a tech spec, durable plan choices (library, migration strategy, boundary placement), and rejected alternatives worth remembering (`status: rejected`). Choices that only matter inside one plan stay in that plan's table.

**Who confirmed it.** `accepted` means a person chose that outcome: they answered the question, stated it, or told you in conversation to pick. It does not cover a run where nobody can answer (AskUserQuestion is unavailable or gets no reply) or one instructed up front to take the recommended options. There:

- write the record as `status: proposed` with `decision-makers: [claude]`;
- add any concept it creates as `proposed`, and leave accepted concepts and records unchanged, so nothing is superseded yet;
- don't mark a spec or plan `approved`;
- list what needs review in your reply.

Only `accepted` records settle anything, so a proposed one is asked again. When a person confirms it, set `status: accepted`, name them in `decision-makers`, and apply any supersede.

**Superseding.** Write the new record with `supersedes: [<old id>]`, then change the old record's `status` to `superseded`. Don't edit the old record's reasoning.

When write-artifact writes these files it adds `last_updated`, `git_commit`, `branch`, and `repository`. Those fields are allowed.

## YAML rules

The checker reads a deliberately small subset of YAML, so files stay easy to write by hand and hard to corrupt:

- Indent with spaces, never tabs. Block mappings, block lists (`- item`), and flow lists (`[a, b]`).
- Quote any value that contains `: ` or starts with `[`, `{`, `"`, `'`, `&`, `*`, `!`, `|`, `>`, `%`, `@`, or a backtick. `historyNote` entries start with a date and a colon, so always quote them.
- Keep a plain value on one line. To wrap long text, use `>` (folded) or `|` (literal) and indent the text under the key.
- Not supported: anchors and aliases, tags, flow mappings, nested flow lists, several documents in one file.
- Comments with `#` are fine.

## Checking files (Gate 1)

```bash
~/.claude/skills/ubiquitous-language/scripts/ontology-check research/
~/.claude/skills/ubiquitous-language/scripts/ontology-check .jeff/
```

Inside the claude-agentic repo the script is at `plugins/domain-design/skills/ubiquitous-language/scripts/ontology-check`. In another skill's SKILL.md body, reference it relative to that skill's own directory, `CLAUDE_SKILL_DIR` + `/../ubiquitous-language/scripts/ontology-check` (written with the usual `${...}` substitution), and pre-approve the same path in `allowed-tools`; write-artifact does this. It needs only `python3`. It checks every scheme, index, and decision file under the given paths against `ontology/taxonomy.schema.json`, plus the rules a schema can't express: concept ids start with their scheme, ids are unique in a file, every scheme file is listed in its `index.yml` (and every listed file exists), a decision's id matches its file name, and the two MADR sections are present. Errors look like:

```
research/glossary/billing.yml: concepts[2].status: 'approved' is not one of: proposed, accepted, deprecated
```

It exits 0 when everything is well formed (or an existing folder holds nothing to check), 1 when a file is malformed, and 2 when a given path doesn't exist, which usually means the command ran from the wrong directory; run it from the project root. Fix every reported line, then re-run.

Gate 2 (SHACL shapes and SPARQL checks against the whole graph, for example "this plan uses a hiddenLabel") is not available yet: `--gate 2` exits 2, and `--gate all` runs Gate 1 with a notice.

## How other skills hook in

Keep the hook in the calling skill to a line or two and link here for the details.

- **Load** (to use canonical names): read `research/glossary/index.yml`, then the schemes it lists. Fall back to `.jeff/glossary/`. If neither exists, carry on silently. For a quick read, the **Terms at a glance** table in `research/ubiquitous-language.md` is generated from the schemes on every run.
- **Propose a term**: `/ubiquitous-language` owns accepted terms. Other skills either list candidates (label, definition, source, code locations) in their own artifact under "Terminology observed" and suggest `/ubiquitous-language`, or append `status: proposed` concepts to a scheme they own (jeff's `discovery` scheme, a DDD context's scheme). They never change or remove an accepted concept.
- **Record a decision**: call the write-artifact skill with `template: decision` and a path under `research/decisions/`; it derives the id, runs Gate 1, and returns `Error:` if the record is invalid. Name the settled concepts in `affects` and the artifact in `source`.
