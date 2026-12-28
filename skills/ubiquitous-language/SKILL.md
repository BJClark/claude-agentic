---
name: ubiquitous-language
description: >-
  Builds and maintains the project glossary as SKOS-style YAML schemes in
  research/glossary/ (one per bounded context), resolves drift, ambiguity, and
  synonymy with the user one conflict at a time, records each resolution as a
  MADR decision in research/decisions/, regenerates research/ubiquitous-language.md,
  and validates with scripts/ontology-check. Use when locking canonical names,
  updating glossary YAML definitions, reconciling conflicting terms, or migrating
  a markdown glossary (e.g. "ubiquitous language", "build a glossary", "resolve
  what Account means"). Do not use for read-only term observation in code (use
  research-codebase) or writing standalone decision records (use write-artifact).
compatibility: Uses git and python3 for scripts/ontology-check validation.
metadata:
  category: planning
  arguments: "[scheme-name]"
  recommended-tier: high
---

# Ubiquitous Language

Find where *one word means two things* (ambiguity) or *two words mean one thing* (synonymy), resolve each conflict with the user, and persist canonical definitions in `research/glossary/`.

```text
Load schemes & canvases → Scan & classify → Resolve conflicts (1 at a time)
  → Write decision records → Edit YAML + regenerate index → Gate 1 check
```

## Rules & Inline Gate 1 Contract

Most failures happen when an agent skips [references/ontology-contract.md](references/ontology-contract.md). These invariants apply on every run:

| Rule | Exact Contract / Why |
|---|---|
| **Authority order** | DDD canvases (`research/ddd/06-canvases.md`, `03-sub-domains.md`, `authority: ddd`) > glossary schemes > conversation. Copy canvas terms verbatim; conflicting chat usage is **Drift**. |
| **YAML is truth** | Edit `research/glossary/<scheme>.yml` in place. `research/ubiquitous-language.md` is generated from YAML—never keep terms only in markdown. |
| **Concept fields** | Required: `id` (`<scheme>/<slug>`), `prefLabel`, `definition`, `status` (`proposed \| accepted \| deprecated` — **never `approved`**), `source`. Unknown keys fail Gate 1. |
| **Decision fields** | Required: `id` (matches filename), `kind: decision`, `title`, `status` (`proposed \| accepted \| rejected \| deprecated \| superseded`), `date`, plus `## Context and Problem Statement` and `## Decision Outcome`. |
| **YAML subset** | Spaces only (no tabs). Quote any value containing `: ` or starting with `` [ { " ' & * ! \| > % @ ` ``. **Always quote `historyNote` entries** (`"YYYY-MM-DD: <change> (decision <id>)"`). |
| **Index & lifecycle** | Every `<scheme>.yml` must be listed in `research/glossary/index.yml` (and vice versa). Never delete concepts (set `status: deprecated`, `isReplacedBy:`); never edit existing decisions (supersede). |
| **No silent choices** | Ask the user with brief context + concrete options for every Drift, Ambiguity, Synonymy, and Cross-context conflict. Pause every 6 questions if items remain. |

## Mode & Inputs

Optional **scheme name** (lowercase slug, e.g. `billing`, `auth`). Choose mode from what exists on disk:
- **Too little context** (< ~6 domain sentences and no scheme name) → Ask the user to describe concepts, actors, and lifecycle events; write nothing.
- **Quick (incremental)**: `research/glossary/index.yml` exists → Skip migration; scan only new/changed terms and unresolved conflicts (skip **Confirmed** and **Known drift**).
- **Migration**: `research/ubiquitous-language.md` exists without `index.yml` (or `.jeff/glossary/` exists without `research/glossary/`) → Follow [references/migration.md](references/migration.md) after confirming with the user.
- **Fresh**: Neither exists → Initialize `index.yml` and the target scheme.

## Workflow

### 1. Load schemes & sync DDD canvases
- **Do**: Check git branch and read `research/glossary/index.yml` plus **every** scheme it lists (needed to catch cross-scheme collisions). Read DDD canvas term tables (`research/ddd/06-canvases.md`, `03-sub-domains.md`) and `.jeff/` discovery files if present. Copy missing canvas terms for the active scheme verbatim as `status: accepted` (`authority: ddd`, `source: research/ddd/06-canvases.md#<context>`).
- **Gate**: Only if the scheme is omitted and 2+ schemes are plausible, ask which scheme (plus `general`) to target.
- **Artifact**: In-memory label table (`id`, `prefLabel`, `altLabel`, `hiddenLabel`, `status`, `source`).

### 2. Scan & classify terms
- **Do**: Extract domain nouns, lifecycle events, actors, and relationships (skip generic programming terms unless domain-loaded). Classify each against loaded schemes:
  - **Confirmed** (matches `prefLabel`/`altLabel`) · **Known drift** (`hiddenLabel` with settling decision/`historyNote`) → no question needed.
  - **New** (unseen) → add as `status: proposed` (ask which scheme only if 2+ could own its lifecycle).
  - **Drift** (unsettled `hiddenLabel` or stretched definition) · **Ambiguity** (1 word → 2 meanings) · **Synonymy** (2+ words → 1 concept) · **Cross-context** (different meaning in another scheme → keep both, link via `closeMatch`).

### 3. Resolve conflicts
- **Do**: Order Drift, Ambiguity, Synonymy, and Cross-context items by blast radius. For each, quote the conflicting usage and recommend a canonical choice with a one-line reason.
- **Gate**: One conflict per prompt using concrete term/outcome options plus `defer` (never generic yes/no). Record deferred items as `status: proposed` with `editorialNote: "deferred: <question>"`.

### 4. Write decisions, schemes & human index
- **Do**: Write **decision records first** via `write-artifact` (`template: decision`, `path: research/decisions/{{date}}-<slug>.md`, `affects: [<concept ids>]`, `source: research/ubiquitous-language.md`). Unconfirmed runs use `status: proposed`, `decision-makers: [claude]`, and leave accepted concepts unchanged. Retry up to twice on `Error:`. Then edit scheme YAML files in place (append new concepts, never reorder/remove; record `decisions:` and quoted `historyNote:`; deprecate renames; link `closeMatch` bidirectionally).
- **Artifact**: Decision records in `research/decisions/`, updated `research/glossary/<scheme>.yml` + `index.yml`, and regenerated `research/ubiquitous-language.md` from [templates/human-index.md](templates/human-index.md) (keep prior **Flagged ambiguities** and **History** lines).

### 5. Run Gate 1 check
- **Do**: Run `scripts/ontology-check research/glossary research/decisions` from the project root.
- **Gate**: If exit 1, fix every reported line (usually YAML quoting, `status` enum, or missing `index.yml` entry) and re-run up to 3 times. Stop and report remaining errors if it still fails—never claim completion with failing Gate 1.

### 6. Summarize
Report **Adopted from canvas**, **Added / updated**, **Resolved** (with decision IDs), **Known drift**, **Deferred**, and the **Gate 1** result.

## Troubleshooting

- **Hundreds of candidate terms**: Ask to scope to top N by frequency, flagged conflicts only, or everything.
- **`write-artifact` fails Gate 1**: Fix the reported frontmatter field or missing MADR heading and resend (if `write-artifact` is unavailable, write directly in the contract shape and validate in Step 5).
- **User overrides a DDD canvas term**: Record the rationale in the decision record; update canvases only through DDD skills.
