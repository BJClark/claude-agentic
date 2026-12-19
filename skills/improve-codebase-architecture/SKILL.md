---
name: improve-codebase-architecture
description: "Finds deepening opportunities in a codebase (clusters of shallow modules that should become one deep module behind a small interface), presents them in a fixed architecture vocabulary with the project's domain names, grills the chosen one through /grill-me, optionally designs its interface twice with parallel architect agents, and hands it to Linear as a ticket. Skips anything a prior decision rejected, records new rejections and durable choices as decision records, and works down the candidate list until the user stops. Use for an architecture review, refactoring opportunities, testability problems, or a module that is hard to change, even if the user never says 'deep module'. Triggers on 'improve architecture', 'architecture review', 'find refactoring opportunities', 'what's shallow in this codebase', 'too many small files', 'this is hard to test', 'deepen X'."
model: opus
allowed-tools: Read, Grep, Glob, Agent, AskUserQuestion, Skill, Write, Bash(git branch *), Bash(git log *), Bash(ls *), Bash(grep *)
argument-hint: [scope-path]
---

# Improve Codebase Architecture

Find places where a cluster of shallow modules should become one deep module: a small interface over a richer implementation. The aim is leverage (more behaviour per unit of interface a caller learns) and locality (change, bugs, and tests concentrated in one place), not tidiness. Grill the best candidate, then turn it into a ticket at the top of the QRSPI flow, and keep going down the list until the user stops.

Rules that hold for the whole run:
- **Two vocabularies.** Shape words come from the `arch` scheme in [glossary/arch.yml](glossary/arch.yml) (Module, Interface, Implementation, Depth, Seam, Adapter, Leverage, Locality; never component, service, API, boundary). Domain names come from the project glossary. "The Purchase Request approval module", not "the ApprovalClient".
- **Rejected stays rejected.** A candidate that matches a `status: rejected` decision record is not presented again; say it was excluded and cite the id. The user can reopen it on purpose.
- **Decisions go through write-artifact**, as MADR records in the project's decisions folder: a lasting rejection, and the grill's durable choices the user selects.
- **Hands off, never edits.** No source code changes (that is `/create-plan` and `/implement-plan`), and no glossary edits: new domain terms go to `/ubiquitous-language`.
- **Verify the walker** before presenting anything. Its claims are often wrong in small ways that change the recommendation.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Last commit**: !`git log -1 --oneline 2>/dev/null || true`
- **Priors present**: !`ls -d research/glossary research/decisions research/ddd .jeff/glossary .jeff/decisions .jeff/OPPORTUNITIES.md .jeff/HYPOTHESES.md 2>/dev/null || true`
- **Rejected decisions**: !`grep -rl --include='*.md' '^status: rejected' research/decisions .jeff/decisions 2>/dev/null || true`

## Initial Response

With a scope path, start Step 1. Without one, brief that a whole-repo walk is slower and broader, suggest a likely scope from the top-level source folders, and ask: **Walk `<suggested path>`** (recommended when one folder dominates), **Whole repo**, or **Cancel** (the user can type another path).

## Brief-then-Ask

Every AskUserQuestion is preceded by a brief in chat: what is being decided, the evidence (file paths, counts, decision ids), and your recommendation with a one-line reason. Option descriptions restate the choice so the option list stands on its own. Lead with the recommended option.

## Step 1: Load the vocabulary and prior decisions

1. Read [glossary/arch.yml](glossary/arch.yml) and [references/LANGUAGE.md](references/LANGUAGE.md) (principles, the deletion test, rejected framings). Read [references/DEEPENING.md](references/DEEPENING.md) for dependency categories.
2. **Project glossary**: `research/glossary/index.yml` and the schemes it lists, else `.jeff/glossary/`. Keep each concept's `id`, `prefLabel`, and `hiddenLabel`s; these name the candidates.
3. **Decisions**: the frontmatter of every record in `research/decisions/` (else `.jeff/decisions/`). Rejected ones become the **exclusion list** (id, title, the modules and move they name; read the body for that). Read in full the accepted ones whose `affects` or title touches the scope. Note which folder holds them: new records go there (`research/decisions/` when neither exists).
4. **DDD**: `research/ddd/06-canvases.md` and `research/ddd/03-sub-domains.md` for the contexts in scope; they say where seams should fall and what is Core.
5. **Jeff**: `.jeff/OPPORTUNITIES.md` and `.jeff/HYPOTHESES.md` for the active outcome.

Missing files are fine; carry on with what exists. Summarize in three or four lines: domain terms in play, exclusions, decisions that bind the scope, contexts.

## Step 2: Walk the code

Spawn one `Explore` agent with model `sonnet` (thoroughness `medium` with a scope, `very thorough` without) using the brief in [references/WALK.md](references/WALK.md), filled in with the arch terms, the glossary names, the exclusion list, the binding decisions, and the contexts. It returns up to 8 candidates in the schema there.

Then verify, as WALK.md describes: read each candidate's load-bearing cited lines, check its dependency category against the code, clear context conflicts no canvas supports, and drop candidates that match an exclusion. Correct fields rather than discard candidates, and say what you corrected. If nothing survives, say plainly that the scope has no clear deepening opportunity, list any exclusions, and stop.

## Step 3: Present and pick

Brief each candidate: name, strength, files, current and proposed shape, dependency category, wins, risk, effort, any context conflict, any decision it relies on. Leave the diagrams for the ticket. List exclusions in one line ("Not re-proposed: `<id>` (merge HoldNotifier into EmailSender)"). End with a **Top recommendation** and one sentence on why.

Ask with up to four options: the top three candidates (label = candidate name, description = "[strength] collapse X/Y into a deep <Name> — top win, effort, category"), plus **Reject or skip one**. More than three candidates: the rest are reachable through the loop in Step 7 or by naming them in Other.

**Rejecting** (a candidate the user turns down, from the pick or later): ask why if the reason isn't given. If the reason will still hold for a future review (a replacement already planned, an owner elsewhere, a constraint the code doesn't show), recommend recording it and ask **Record as a rejected decision** / **Just skip it this time**. Record with write-artifact, `template: decision`, `status: rejected`, the candidate's move as the title, the reason in Decision Outcome, `source` = the scope path (exact args in [references/TICKET.md](references/TICKET.md), "Decision records"). A reply starting `Error:` means nothing was written: fix and retry once. Then present the remaining candidates again; with one left, ask **Grill `<name>`** / **Reject or skip it**.

A context conflict on the chosen candidate: ask **Reshape it to stay inside `<context>`** / **Proceed and flag the boundary** / **Drop it** before grilling.

## Step 4: Grill the chosen candidate

Write a three-to-five paragraph brief: the deep module, its interface sketch, what sits behind the seam, the dependency category, binding decision ids, and the open questions you can see (what goes behind the seam, extraction order, how tests change). Invoke `Skill(skill: "grill-me", args: "orchestrated: <brief>")`. grill-me asks the user its own questions and then returns the block below; don't ask them again.

It returns a findings block with **Resolved**, **Deferred**, **New open questions**, **Vocabulary drift**, **Strategic conflicts**, **Decision candidates**, and **Amendments**. Merge it:
- Resolved and Amendments update the proposed shape and the after diagram.
- Deferred and New open questions become the ticket's open items. A deferred blocker marks the candidate `needs-more-design`.
- Vocabulary drift rows and Decision candidates wait for the handoff in Step 6.
- Branches that belong to another candidate from this walk go on the running list (Step 7) under that candidate, not into this ticket.
- A strategic conflict or blocker that invalidates the candidate: say so and go back to Step 3 with the rest.

## Step 5: Design the interface twice (only when it earns it)

Only when the grill left at least two open questions about the interface shape. Brief the open questions and ask **Design it twice** (three parallel `architect` agents on `sonnet`, a few minutes) / **Use the grilled sketch**. If chosen, follow [references/INTERFACE-DESIGN.md](references/INTERFACE-DESIGN.md), then ask which design (or hybrid) to take. Two rounds without a winner means the design isn't ready: recommend `/tech-spec` at handoff.

## Step 6: Handoff

Brief the finished candidate, then ask in one AskUserQuestion call (the only place this skill batches questions):
1. **Next step**: **Create a ticket** (recommended: the linear skill, then improve-issue), **Go to /tech-spec** (recommended when at least two design branches are still open), **Save a draft**, or **Stop**.
2. **Decision records** (only with grill Decision candidates; `multiSelect: true`): one option per candidate, labeled with its title, described by the choice and why it is durable.
3. **Glossary** (only with drift rows whose action isn't `none`): **Run /ubiquitous-language with these rows** (recommended) or **Leave them in the ticket**.

Then act in this order, so later steps can cite earlier ids:
1. Selected decision records via write-artifact (`template: decision`, `status: accepted`, `affects` from the candidate, `source` = the saved draft's path, else the scope path). Unselected candidates stay in the ticket's Decisions section as "not recorded". If no person confirmed it (nobody can answer, or the run was told to take recommended options), write `status: proposed` with `decision-makers: [claude]`, including for rejections.
2. The ticket body from [references/TICKET.md](references/TICKET.md), citing the new and binding decision ids.
3. The chosen next step: the linear skill then improve-issue, or `/tech-spec` on a saved draft, or the draft alone (TICKET.md, "Draft fallback"). If the linear skill fails, save the draft and say which step failed.
4. `Skill(skill: "ubiquitous-language", args: "<scheme> — drift from the architecture review of <scope>: <rows>")` when chosen.

## Step 7: Next candidate, or stop

Keep a running list in chat: presented, ticketed, drafted, rejected (with ids). Then ask:
- **Next: `<name>`** (the best remaining candidate from this walk; recommended while any remain),
- **Walk again** (a second walk that excludes everything handled so far; at most two walks per session),
- **Stop**.

With none left from this walk, drop **Next** and still ask **Walk again** / **Stop**. Stop without asking when none remain after the second walk. End with the summary: tickets with ids or URLs, drafts with paths, decision records written, rejections, and drift handed off. A later session finds the rejections through Step 1, so nothing else needs saving.

## Guidelines

1. **Deepen, don't split.** Consolidation is the default move; a split serves the deepening of a sibling.
2. **Deletion test before proposing.** If deleting a module wouldn't concentrate complexity somewhere, merging it is premature.
3. **One adapter is a hypothetical seam; two make it real.** Don't propose a port without a second adapter in sight.
4. **Respect canvases and decisions.** A candidate that crosses a bounded context or contradicts an accepted decision needs the user's explicit go-ahead.
5. **Grill before ticketing.** An ungrilled ticket has fake resolution.
6. **Be opinionated.** Recommend one candidate and one design; the user wants a strong read, not a menu.

## Troubleshooting

- **Every candidate looks the same**: the walk was too narrow; offer to widen the scope or walk again with `very thorough`.
- **The user rejects the vocabulary** ("we don't say module"): the arch words are deliberate so reviews stay comparable. Offer to put their term in the ticket next to it; if it is a domain term, send it to `/ubiquitous-language` as a drift row.
- **No glossary, decisions, or canvases**: proceed on code alone, name candidates descriptively, and offer the surfaced domain terms to `/ubiquitous-language` at handoff.
- **The walker's history ranking is empty** (shallow git history): rank by leverage over effort and say so.
- **write-artifact replies `(Gate 1 skipped: …)`**: the record was written but not checked, usually because the ubiquitous-language skill isn't installed; mention it in the summary.
- **The code already contradicts an accepted decision** (e.g. a store the decision rejected): that's drift, not a reason to reopen the decision. Say so in the candidate brief; a candidate that brings the code back in line cites the decision as binding, and the grill doesn't ask it again.
