---
name: grill-me
description: "Stress-tests a plan, tech spec, ticket, or design by walking its undecided branches one question at a time, recommending an answer for each. Closes what the code, DDD canvases, glossary (research/glossary/), or prior decision records (research/decisions/) already settle instead of asking, flags vocabulary drift and boundary edge cases, and at the end records the durable choices the user picks as MADR decision records and hands drift to /ubiquitous-language. Use to harden a draft before /create-plan, shake out hidden assumptions in a tech spec, or interrogate a ticket or PR before work starts. Triggers on 'grill me', 'grill this spec', 'stress-test my plan', 'poke holes in X', 'grill me on ENG-1234', 'interrogate this design', 'what haven't we decided yet'."
model: sonnet
allowed-tools: Read, Grep, Glob, Agent, AskUserQuestion, Skill, Edit, Write, Bash(git branch *), Bash(git log *), Bash(gh pr view *), Bash(ls *), Bash(find *)
argument-hint: [artifact-path | ticket-id | pr-number | topic]
---

# Grill Me

Find the branches of a plan that aren't decided yet, ask about them one at a time, and offer a recommended answer for every question. A grill is not a critique: critique measures a draft against principles, a grill forces each un-made choice into the open. The recommendation is what turns interrogation into collaboration.

Rules that hold for the whole run:
- **One question per turn**, always with a recommended answer and a `defer` option, briefed first (see Brief-then-Ask). A bare question is a bug. The handoff's single batched call is the only exception.
- **Settled stays settled.** When an accepted decision record, a DDD canvas, or the code answers a branch the artifact leaves open, cite it and move on. When the artifact *proposes the opposite* of an accepted decision or canvas, that is a contradiction, not a settled item: ask one keep / supersede / defer question, because the author may mean to overturn it.
- **The glossary is authority.** Term meanings come from the YAML schemes. A word that is already an `altLabel` or `hiddenLabel` of one concept is cited, not asked. Drift is recorded and handed to `/ubiquitous-language`; this skill never edits glossary files.
- **Decision records** are written only through the write-artifact skill, only for the choices the user selects at handoff, and an existing record's reasoning is never edited.
- **Orchestrated mode writes nothing.** When another skill invoked you, return the findings block and let the caller own the artifact.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Last commit**: !`git log -1 --oneline 2>/dev/null || true`
- **Open PR on branch**: !`gh pr view --json number,title,url 2>/dev/null || echo "(none)"`
- **Priors present**: !`ls -d research/glossary research/decisions research/ddd research/ubiquitous-language.md .jeff/glossary .jeff/decisions .jeff/STORY_MAP.md .jeff/OPPORTUNITIES.md .jeff/HYPOTHESES.md 2>/dev/null || true`
- **Recent drafts**: !`find research plans -maxdepth 1 -name '*.md' -mtime -14 2>/dev/null | sort | tail -6 || true`

## Initial Response

**Mode.** Orchestrated if you were invoked through the Skill tool while following another skill's step (for example improve-codebase-architecture's Step 4), or the arguments start with `orchestrated:`. Otherwise standalone.

**Resolve the input** in this order:
1. A Linear ticket id (`(?i)(ENG|PLAT|OPS|STELLAR|MEERKAT|KICKPLAN|AURA)-\d+`): fetch it with the Linear MCP; the body plus comments is the artifact. An empty body goes to `/improve-issue` first, because a grill needs material.
2. A PR number or URL: `gh pr view <n> --json title,body,files`; the description plus changed files is the artifact.
3. An existing `.md` path: read it completely. This is the artifact.
4. Free-form prose (or an orchestrated brief): the artifact is the prose plus the conversation; note that no durable file exists.
5. Empty: if a draft was discussed in this conversation, use it and say so. Otherwise print the usage below and wait.
```
I'll grill you on a plan, spec, ticket, or design until the decision tree is resolved.
  /grill-me research/2026-04-21-auth-techspec.md   (artifact)
  /grill-me ENG-1234                               (Linear ticket)
  /grill-me 567                                    (PR)
  /grill-me "move billing out of the monolith"     (topic)
```

## Brief-then-Ask

Every AskUserQuestion carries substance:
1. **Brief** (in chat, right before the question): name the decision in full, say in 1–3 sentences why it is load-bearing for this artifact, and give your **recommended answer** with a one-line reason and what the alternatives trade off.
2. **Ask**: option labels are short names of the choices, the recommended one first; each description restates its choice so the option list stands alone; always include `defer` ("Skip — leave this open in the outcomes").

Avoid "What do you think?", stacking several questions in one, and asking what a file already answers.

## Step 1: Read the artifact

Read it completely, plus any research, spec, or plan it links. State in chat what it **claims to decide** and what it **leaves open**. If it came from `/tech-spec`, its "Open questions" and "Alternatives considered" sections are pre-mapped branches; keep their wording.

## Step 2: Load the priors

Read what the Priors line shows exists; skip missing files silently and never create them here.
- **Glossary**: `research/glossary/index.yml`, then each scheme it lists; if absent, `.jeff/glossary/`. Each concept has an `id`, `prefLabel`, `altLabel`, `hiddenLabel` (words to avoid), `definition`, and `status`. The **Terms at a glance** table in `research/ubiquitous-language.md` is the same data in one table, fine for a quick read.
- **Decision records**: `research/decisions/*.md`, else `.jeff/decisions/*.md`. Read the frontmatter of each (`id`, `title`, `status`, `affects`); read the body of the accepted ones the artifact touches. Remember which folder holds them: that is where new records go.
- **DDD**: `research/ddd/06-canvases.md` (bounded context and aggregate canvases) and `research/ddd/03-sub-domains.md` (Core / Supporting / Generic). On a large DDD folder, read only the context the artifact touches; if you can't tell which, ask.
- **Jeff**: `.jeff/STORY_MAP.md`, `.jeff/OPPORTUNITIES.md`, `.jeff/HYPOTHESES.md` for the slice in scope, the active outcome, and running experiments.

Summarize the **domain frame** in 4–6 lines: the canonical terms in play (with ids), the bounded context and its classification, the accepted decisions that touch this artifact, and the active outcome or hypothesis. If nothing exists, say "No glossary, decision, DDD, or Jeff priors found; grilling from the artifact only" and continue.

## Step 3: Build the decision tree

Spawn one `Explore` agent with model `haiku`. It reads the code so your context doesn't fill with file dumps. Brief it with:
- the full artifact text and the domain frame;
- the glossary labels as `label → concept id (prefLabel / alt / hidden)` lines, and the accepted decisions as `id: title` lines;
- this task: find every decision that is (a) named but unresolved, (b) implied but unnamed, (c) contradicted by the code, (d) using a term that is a `hiddenLabel`, conflicts with a definition, or is missing from the glossary, (e) contradicting a canvas, an accepted decision, or an active Jeff outcome or hypothesis, or (f) on a boundary between aggregates or contexts with no owner, phrased as one concrete scenario that forces it;
- the return shape: a JSON list in dependency order, each item `{id, parent, question, flag, settled_by: code|decision|canvas|glossary|null, evidence: file:line, recommended, alternatives (max 3, one-line trade-off each)}`.

**Merge and verify** before asking anything:
- Fold in the artifact's own open questions. On a duplicate, keep the artifact's wording and the tree's dependencies.
- Spot-read the cited line for every item with `settled_by` set. Keep it closed only if the line really settles it; otherwise clear `settled_by`.
- Count the items that still need asking (`settled_by: null`). Count them yourself; the worker's count isn't reliable.
- More than 15 to ask: Brief-then-Ask once with **Top N by blast radius** (recommended, N≈8), **Grill all**, or **Pick a subtree** (name them).

Keep the list in chat as a short numbered checklist and update it every few questions.

## Step 4: Grill loop

Walk the list in dependency order, one item per turn:
- **Contradicts an accepted decision or canvas** (e), even when the worker marked it `settled_by`: the artifact proposes the opposite of something already decided. The Brief cites the record (*"The spec adds a separate Approval Service; decision `2026-11-30-approval-state-on-purchase-request` chose state on the Purchase Request aggregate and rejected that service"*) and recommends keeping it. Options: keep it (the artifact needs amending), supersede it (a new record replaces it at handoff), or defer. Children of the contradicted branch (the service's table, its HTTP API) close with the answer; don't ask them separately.
- **Settled** (`settled_by` set, no contradiction): the artifact leaves it open and a source answers it. State the finding with its citation (*"The Billing canvas says a Purchase Request over $10,000 needs two Reviewers"*). Don't ask.
- **Vocabulary drift** (d): if the artifact's word is already an `altLabel` or `hiddenLabel` of a concept in the scheme the artifact is about, cite it (the same word as a `prefLabel` in another scheme is the normal cross-context case, not a conflict) and record a drift row with action `none` (*"'account' is a hidden label of `billing/customer`"*); don't ask. Ask only when the meaning is open: a word missing from the glossary, a word hidden under two concepts, or a use that stretches a definition. The Brief names the conflict with ids and recommends the `prefLabel` or a new proposed concept. Record a drift row either way (format in [references/outcomes.md](references/outcomes.md)).
- **Boundary** (f): lead with the scenario (*"when Alice partially refunds order #42, which context publishes the event?"*), name the two candidate owners, and recommend the side the canvas supports.
- **Anything else**: Brief-then-Ask with the tree's alternatives plus `defer`.

If an answer invalidates a parent decision, stop, surface the conflict, and ask whether to rewind (re-open the parent) or branch (record both as contingent). If an answer suggests the code speaks to a later item, read it before asking.

## Step 5: Summarize

Print the summary in chat with these headings (in chat and in Grill Outcomes, omit empty ones; the orchestrated findings block keeps every heading, with `(0)` when empty, because callers parse them): **Resolved** (answer and how: user, code `file:line`, decision id, canvas, glossary id), **Deferred** (reason and a forcing function such as "before /create-plan"), **New open questions**, **Vocabulary drift** (drift rows), **Strategic conflicts**, and **Decision candidates**.

Decision candidates are the resolved choices a later reader would otherwise re-litigate: **hard to reverse**, **surprising without context**, and a **real trade-off**. List at most 4, highest blast radius first. Naming choices are not candidates; they travel as drift rows, and `/ubiquitous-language` records them.

## Step 6: Handoff

**Orchestrated**: return the findings block from [references/outcomes.md](references/outcomes.md) as your final output and stop. Don't ask, don't write.

**Standalone**: Brief once, then ask in one AskUserQuestion call with up to three questions:
1. **Persist the outcomes**: append `## Grill Outcomes (YYYY-MM-DD)` to the artifact (recommended when it's a writable file), save as `research/YYYY-MM-DD-grill-<slug>.md` (recommended for prose or read-only input), post as a comment (ticket or PR), or don't persist.
2. **Decision records** (only with candidates; `multiSelect: true`): one option per candidate, labeled with its short title, description = the chosen option and why it qualifies.
3. **Glossary** (only with drift rows that need action): run `/ubiquitous-language` now with the rows (recommended), or leave them in the outcomes.

Then act in this order, because the outcomes cite the new ids:
1. **Records**: for each selected candidate, call the write-artifact skill with `template: decision`, a path in the decisions folder from Step 2 (`research/decisions/` unless the project keeps them only in `.jeff/decisions/`), `affects` (concept ids it settles, if any), `source` (the artifact path), and `supersedes` when it replaces a record. Exact args in [references/outcomes.md](references/outcomes.md). A reply starting `Error:` means no file was written: fix the args and retry once, then report it. After a supersede, change only the old record's `status:` line to `superseded`. If no person confirmed it (nobody can answer, or the run was told to take recommended options), write `status: proposed` with `decision-makers: [claude]` and supersede nothing.
2. **Outcomes**: write them where the user chose, citing the new decision ids under Resolved. Where an answer means the artifact's body is now wrong (a kept decision it contradicted, a renamed term), list the needed edits under **Amendments** in the outcomes rather than rewriting the body; the author or the owning skill applies them.
3. **Glossary**: invoke the ubiquitous-language skill with the drift rows and the artifact path.

If the input came from `/tech-spec` and a deferred item still passes the three-prong test, suggest `/tech-spec` on that subtree in the final message.

## Guidelines

1. **Code beats chat.** If a read answers it, read; every question you don't ask is a win.
2. **Respect dependency order.** Settling a child before its parent causes whiplash when the parent changes.
3. **Defer is a valid outcome.** Surfacing a decision with a forcing function is a win; forcing it isn't.
4. **Never invent structure.** Use the artifact's own open questions verbatim.
5. **Canvases and accepted decisions beat fresh architecture.** Grill what isn't decided; relitigate only on purpose, through supersede.
6. **Scenarios over abstractions** on any boundary question.
7. **Keep the headings stable.** Callers parse Resolved / Deferred / New open questions.

## Troubleshooting

- **"Just pick whatever you recommend"**: accept it and mark those items `chosen by: claude` in the outcomes so readers see they weren't user-validated.
- **AskUserQuestion is unavailable** (run as a subagent): stop with "grill-me needs interactive questions; run it from the main session." Orchestrated mode from a main-session skill is fine.
- **The glossary and a canvas disagree, or a canvas term is missing from the glossary**: don't pick a side mid-grill. Treat the canvas as authoritative for this grill, add a drift row, and recommend `/ubiquitous-language` to reconcile.
- **A prior cites a file that doesn't exist** (a canvas, a research doc): it settles nothing; clear any `settled_by` that rests on it and list the dangling reference under New open questions.
- **Priors only in `.jeff/`**: use them exactly as the `research/` ones; new records go to `.jeff/decisions/`.
- **The user contradicts the artifact's own claim**: stop and ask whether to amend the artifact before continuing; a grill on a wrong artifact produces wrong answers.
