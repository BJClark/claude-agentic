---
name: ubiquitous-language
description: "Builds and maintains the project glossary as SKOS-style YAML schemes in research/glossary/ (one per bounded context), resolving drift, ambiguity, and synonymy with the user one conflict at a time and recording each resolution as a MADR decision in research/decisions/. Adopts DDD canvas terms as authoritative, keeps research/ubiquitous-language.md as the readable index, and validates everything with the bundled Gate 1 checker. Use when names are drifting in a discussion, before /tech-spec or /create-plan to lock vocabulary, after /research-codebase or /grill-me to harden terms, or to migrate an old markdown glossary. Triggers on 'ubiquitous language', 'build a glossary', 'update the glossary for X', 'we keep using different words for the same thing', 'canonical names', 'harden the vocabulary'."
model: opus
argument-hint: [scheme-name]
allowed-tools: Read, Grep, Glob, Write, Edit, AskUserQuestion, Skill, Bash(git branch *), Bash(ls *), Bash(${CLAUDE_SKILL_DIR}/scripts/ontology-check *)
---

# Ubiquitous Language

The job is to find where *one word means two things* or *two words mean one thing*, settle each case with the user, and record the result where every other skill can read it. Documenting every noun is not the job.

Rules that hold for the whole run:
- **The YAML schemes in `research/glossary/` are the source of truth.** `research/ubiquitous-language.md` is a readable index generated from them; never keep terms only in the markdown.
- **DDD canvas terms win.** They are copied into their scheme as written and never redefined from chat. A chat usage that conflicts with one is Drift.
- **Never decide a conflict yourself.** Every Drift, Ambiguity, and Synonymy gets a Brief-then-Ask question.
- **Every resolution becomes a decision record**, linked to the concepts it settles.
- **Never delete a concept or a decision.** Deprecate concepts; supersede decisions.
- **Not done until Gate 1 passes.**

Field names, file layout, YAML rules, and the decision format are in [references/ontology-contract.md](references/ontology-contract.md). Read it before writing any file in a run.

**Input**: $ARGUMENTS — optional scheme name (a lowercase slug such as `billing`, `auth`, `ingest`).

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Glossary**: !`ls research/glossary/ 2>/dev/null || echo "(no research/glossary/)"`
- **Old markdown glossary**: !`ls research/ubiquitous-language.md 2>/dev/null || echo "(none)"`
- **DDD artifacts**: !`ls research/ddd/ 2>/dev/null || echo "(none)"`
- **jeff artifacts**: !`ls .jeff/ .jeff/glossary/ 2>/dev/null || echo "(none)"`

## Initial Response

Pick the mode from Current Context:

1. **Too little material** (fewer than about six domain-relevant sentences in the conversation and no scope given):
   ```
   I build and maintain the project glossary (research/glossary/) from our conversation.

   There isn't enough domain material in our chat yet. Tell me about the domain
   (the concepts, actors, lifecycle events, things that get created, moved, or settled),
   then call /ubiquitous-language, or pass a scheme name:

     /ubiquitous-language billing
   ```
   Then wait. Write nothing.
2. **`research/glossary/index.yml` exists**: incremental run. Begin Step 1.
3. **`research/ubiquitous-language.md` exists but `index.yml` doesn't**: it is an old-format glossary. Run the migration in [references/migration.md](references/migration.md) first (it asks before changing anything), then begin Step 1.
4. **Neither exists**: fresh run. Begin Step 1.

**Scope.** The argument names the scheme. Without one, infer it from the conversation (a bounded context or area such as `billing`). If two or more schemes are plausible, ask with AskUserQuestion, offering the candidates you found plus `general`.

## Brief-then-Ask

Every AskUserQuestion in this skill:

1. **Brief**: names the conflict, quotes the conflicting usages (*"'account' was used for both the buyer organization and the login identity"*), and recommends a canonical choice with a one-line reason.
2. **Ask**: the options are the actual candidate terms or outcomes, each with a one-line meaning, plus `defer`. Never a generic yes/no.

## Process

### Step 1: Load

1. Read `research/glossary/index.yml` and **every** scheme it lists, not only the scope's, because cross-scheme links (`closeMatch`) and collisions only show up across schemes. Keep in mind each concept's `id`, labels, `status`, `source`, and scheme `authority`.
2. If `research/ddd/` exists, read the **Ubiquitous Language** section of each Bounded Context Canvas in `research/ddd/06-canvases.md` and each context's **Core vocabulary** in `research/ddd/03-sub-domains.md`.
3. **Canvas sync** (no question needed; the authority order is already decided): for the scope's context, every canvas term missing from the scheme is added as a concept with `status: accepted`, the canvas definition verbatim, and `source: research/ddd/06-canvases.md#<context>`. The scheme gets `authority: ddd`. Report these as "adopted from canvas" in Step 6.
4. If `.jeff/glossary/` exists and `research/glossary/` doesn't, offer the move in [references/migration.md](references/migration.md) ("jeff fallback"). If both exist, read both and treat `research/` as canonical.
5. If `.jeff/` exists, read `.jeff/STORY_MAP.md`, `.jeff/OPPORTUNITIES.md`, and `.jeff/HYPOTHESES.md` when present. Names that recur there are strong candidates.
6. If nothing exists yet, carry on silently. Don't flag the absence.

### Step 2: Scan and classify

Extract from the conversation:
- **Nouns**: things created, changed, moved, counted, owned.
- **Lifecycle events**: transitions between states (*submitted*, *approved*, *shipped*).
- **Actors**: people or systems that act (*Customer*, *Reviewer*).
- **Relationships**: "an X has many Y", "an X produces a Y".

Skip generic programming words (array, endpoint, cache) unless they've taken on domain meaning.

Classify each term against the loaded schemes:

| Class | Test |
|---|---|
| **Confirmed** | Matches a concept's `prefLabel` or `altLabel` with the same meaning. |
| **New** | Matches nothing. |
| **Known drift** | Matches a `hiddenLabel` on a concept whose `decisions:` or `historyNote` already settle that word (migrated glossaries record past resolutions only in `historyNote`). Don't ask again; list it in the summary with the canonical term. |
| **Drift** | Matches a `hiddenLabel` with no settling decision, or uses an accepted term in a way its definition rules out. A canvas definition stretched by chat (the canvas says *prior to approval*, the chat keeps using the term after approval) is Drift too: ask, don't just flag it. |
| **Ambiguity** | One word used for two different things in the conversation. |
| **Synonymy** | Two or more words used for one thing. |
| **Cross-context** | The word is a `prefLabel` in another scheme with a different meaning. Recommend two concepts, one per scheme, linked by `closeMatch`. Merging them is the anti-pattern. |

### Step 3: Resolve (turn-based loop)

1. Order the Drift, Ambiguity, Synonymy, and Cross-context items by blast radius (how often each appeared).
2. Brief-then-Ask one question per item. Examples:
   - **Drift**: *"`order` in chat means what the Billing canvas calls `Purchase Request`. Recommend adopting `Purchase Request` and listing `order` as a hidden label."* Options: adopt the canvas term / override it (give a reason) / defer.
   - **Ambiguity**: *"`account` meant the buyer organization and the login identity. Recommend splitting into `Customer` and `User`."* Options: that split / another split via Other / defer.
   - **Synonymy**: *"`shipment`, `delivery`, and `dispatch` name one thing. Recommend `Shipment`."* Options: each candidate / defer.
   - **Cross-context**: *"`Order` in Fulfillment is the approved request being shipped; in Billing the pre-approval request is `Purchase Request`. Recommend keeping both, linked by closeMatch."* Options: keep both and link them / merge into one / defer.
3. After an answer, record the outcome in memory (the concepts it creates or changes, and the decision it needs). After every **6** questions, if items remain, ask: **Keep resolving** (n left) / **Stop and defer the rest**.
4. Deferred items become concepts with `status: proposed` and `editorialNote: "deferred: <the open question>"`, so the next run picks them up.
5. Confirmed, Known drift, and New terms need no question, with one exception: when other schemes exist and a New term could belong to more than one (a *Shipment* in `billing` or `fulfillment`), ask which scheme with AskUserQuestion, recommending the one whose context owns the lifecycle. New terms enter as `status: proposed` unless the user said they're settled.

### Step 4: Write

**4a. Decision records first**, so their ids exist before the schemes reference them. For each resolution (not for deferrals, Confirmed, or New), call the write-artifact skill with the Skill tool:

```
path: research/decisions/{{date}}-<slug-of-the-outcome>.md
template: decision
frontmatter:
  title: <the outcome, e.g. Split account into Customer and User>
  status: accepted
  decision-makers: [user]
  affects: [<every concept id created or changed>]
  source: research/ubiquitous-language.md
---BODY---
# <title>

## Context and Problem Statement
<the conflicting usages, quoted>

## Considered Options
- <each option you offered>

## Decision Outcome
Chosen option: "<choice>", because <the user's reason or your recommendation's reason>.
```

If no person confirmed it (nobody can answer, or the run was told to take recommended options), use `status: proposed` and `decision-makers: [claude]`, add its new concepts as `proposed`, and leave accepted concepts unchanged ([contract](references/ontology-contract.md), Who confirmed it).

The id is the file name without `.md`. Check the one-line result: `Error:` means nothing was written; fix what it names and resend (at most twice). If the slug already exists for an unrelated decision, add `-2`.

**4b. Schemes.** Edit scheme files in place; create a file only for a new scheme, and add it to `index.yml` in the same step. For every change:
- add new concepts at the end of `concepts:`; never reorder or remove existing ones
- add avoided words to `hiddenLabel`, accepted variants to `altLabel`
- add the decision id to the concept's `decisions:` list
- append a quoted `historyNote` entry: `"YYYY-MM-DD: <what changed> (decision <id>)"`
- a rename: deprecate the old concept (`status: deprecated`, `isReplacedBy: <new id>`) and create the new one
- cross-context: create the concept in its own scheme and add `closeMatch` on both sides

**4c. Human index.** Regenerate `research/ubiquitous-language.md` from [templates/human-index.md](templates/human-index.md): the schemes table, a **Terms at a glance** table built from the YAML (other skills read meanings from it, so include every accepted and proposed concept), the example dialogue (rewrite it only when this run added or renamed accepted terms; otherwise keep it), appended flagged ambiguities, the decisions written this run, and one appended History line. Keep existing Flagged ambiguities and History lines; they are append-only.

### Step 5: Gate 1

```bash
${CLAUDE_SKILL_DIR}/scripts/ontology-check research/glossary research/decisions
```

Exit 0: continue. Exit 1: fix each reported line (the contract's YAML rules cover most of them: quote values containing `: `, keep plain values on one line, list every scheme in `index.yml`) and re-run, at most 3 times. If it still fails, stop and report the remaining errors; don't describe the run as complete.

### Step 6: Summary

Print:
- **Adopted from canvas**: terms copied from DDD canvases.
- **Added / updated**: new concepts and labels, by scheme.
- **Resolved**: one line per resolution with its decision id.
- **Known drift**: words from chat that the glossary already settled, with the term to use instead.
- **Deferred**: open items now marked `proposed`.
- **Gate 1**: passed, or the remaining errors.

End with: "Glossary in `research/glossary/` (index: `research/ubiquitous-language.md`). Re-run `/ubiquitous-language [scheme]` whenever the vocabulary drifts."

## Example

Conversation: "When a customer's account submits an order, finance approves it… the account is also what people log in with… ops calls a shipment a dispatch." The Billing canvas defines `Purchase Request` and `Customer`.

Result after three answers (adopt canvas term, split account, pick Shipment):
- `research/glossary/billing.yml`: `billing/purchase-request` (`hiddenLabel: [order]`, canvas source), `billing/customer` and `billing/user` (both with `hiddenLabel: [account]`), `billing/shipment` (`hiddenLabel: [delivery, dispatch]`)
- three files in `research/decisions/`, each with `affects` naming those ids
- `research/ubiquitous-language.md` regenerated; Gate 1 passed

## Troubleshooting

- **A markdown glossary exists next to `research/glossary/`** → it's the index; regenerate it from the YAML. If it has hand-added terms the YAML lacks, treat them as New candidates and ask before adopting them.
- **The canvas and the chat disagree** → Drift. If the user overrides the canvas, record the reason in the decision; the canvas itself is changed only through the DDD skills.
- **Hundreds of candidate terms** → Brief-then-Ask for scope: top N by frequency / only flagged conflicts / everything. Default to top N.
- **write-artifact returns `Error: Gate 1: …`** → the decision's frontmatter or sections are wrong; fix the args and resend. If write-artifact isn't installed, write the record directly in the contract's format and let Step 5 check it.
- **The user wants a different output location** → `research/glossary/` and `research/decisions/` are shared with other skills; explain that, and only move them if the user insists, noting the location in the index's History.

## Guidelines

1. **Defer to DDD, don't compete with it.** Canvas terms are copied in and cited, never reworded.
2. **Opinionated over neutral.** A glossary with three equal names for one concept has failed; pick one and hide the rest.
3. **Flag, don't hide, conflicts.** Resolved ambiguities stay visible in the index's Flagged ambiguities and in decision records.
4. **Additive on re-run.** Never drop a concept; confirm it, extend it, or deprecate it with a pointer to its replacement.
5. **Only domain language.** "A file is a file" is not ubiquitous language.
6. **One directory, one index.** Schemes are separate files (decision `2026-11-29-scheme-per-file`), but they live in one folder behind one `index.yml`, so nothing rots in a forgotten copy.
7. **Never decide a conflict yourself.** Silent resolution is how glossaries end up wrong.
