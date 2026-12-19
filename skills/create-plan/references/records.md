# Records: the plan, its decisions, terms, and the glossary handoff

Referenced from `SKILL.md` Steps 6 and 8. Field rules for decision records and glossary concepts are in the ubiquitous-language skill's `references/ontology-contract.md`; this file only shows how create-plan fills them.

## Contents

1. Plan args
2. Decision args
3. Decision ID column
4. Terms introduced/changed and the glossary handoff

## 1. Plan args

write-artifact's `plan` template injects `date`, `last_updated`, `git_commit`, `branch`, `repository`, and `kind: plan`, and writes `# <title>` as the heading, so the body starts at `## Overview`. Pass `ticket: none` when there's no ticket (an omitted key becomes `TBD`). Keys after `status` are appended in order. Call `Skill(skill: "write-artifact", args: <this block>)`:

```
path: plans/{{date}}-eng-2310-two-reviewer-approval.md
template: plan
frontmatter:
  title: "ENG-2310: Two Reviewers for large Purchase Requests"
  ticket: ENG-2310
  status: draft
  tech_spec: research/2026-12-14-techspec-two-reviewer-approval.md
  research_doc: research/2026-12-12-eng-2310-purchase-request-approval.md
  decisions: [2026-12-14-two-reviewer-approval, 2026-11-30-approval-state-on-purchase-request, 2026-12-16-distinct-reviewer-approvals, 2026-12-16-second-approval-threshold]
---BODY---
## Overview
...
```

- `tech_spec`, `research_doc`: `null` when absent.
- `decisions`: every id in the Decision ID column, inherited and new.
- Keep the ticket id in the title or Overview; `/qrspi` and the Linear sync find plans by it.

## 2. Decision args

One call per confirmed durable row, same date as the plan. When the user confirmed the choice in Step 3 and again in Step 6, `status: accepted` and `decision-makers: [user]`; when no person did, `proposed` and `[claude]`. Call `Skill(skill: "write-artifact", args: <this block>)`:

```
path: research/decisions/{{date}}-distinct-reviewer-approvals.md
template: decision
frontmatter:
  title: Two approvals means two distinct Reviewers
  status: accepted
  decision-makers: [user]
  affects: [billing/purchase-request]
  source: plans/2026-12-16-eng-2310-two-reviewer-approval.md
---BODY---
# Two approvals means two distinct Reviewers

## Context and Problem Statement
ENG-2310 requires two approvals for a Purchase Request over $10,000. Does a second approval by the same Reviewer count?

## Considered Options
- Two distinct Reviewer ids; a repeat approval by the same Reviewer is ignored
- Any two approvals, same Reviewer allowed

## Decision Outcome
Chosen option: "Two distinct Reviewer ids", because one person approving twice must not satisfy a four-eyes rule.

### Consequences
- Good: the rule finance asked for holds even if a Reviewer double-clicks.
- Bad: the Purchase Request must store Reviewer ids, not a count.

## More Information
Plan: plans/2026-12-16-eng-2310-two-reviewer-approval.md (Technical Decisions)
```

- Considered Options: the options from the Step 3 question, at least two.
- `affects`: concept ids from the label table that this choice settles. Omit it when none apply (no glossary, or a purely technical choice such as a schema-migration mechanism).
- Superseding: add `supersedes: [<old id>]`, and say in Context why the old record no longer holds. After it's written, change only the old record's `status:` line to `superseded`; never edit its reasoning.
- The reply is one line. `Wrote … (Gate 1 passed)` means done. `Error: …` means nothing was written: usual causes are a status outside `proposed | accepted | rejected | deprecated | superseded`, a title with an unquoted `: `, or a missing section. Fix and resend once.

## 3. Decision ID column

| Row kind | Decision ID cell |
|---|---|
| Settled by the tech spec | the spec's `decision:` id |
| Settled by an accepted record | that record's id |
| New durable row, record written | the new record's id |
| Superseding row | the new record's id; mention the old id in Rationale |
| Plan-local, or a record that failed twice | `—` |

Every id in the column must name a file in the decisions folder; dates alone ("2026-11-30") are not ids.

## 4. Terms introduced/changed and the glossary handoff

The plan's last section before References. One row per domain noun the plan introduces or uses differently from the glossary, in the same format as tech-spec, grill-me, and research-codebase, so `/ubiquitous-language` takes the rows as they are:

```
- <term as written in the plan> → <concept id | new in <scheme>> — <action> — <one-line meaning> (<where in the plan>)
```

| Action | When |
|---|---|
| `none` | A prefLabel or altLabel used as defined. List it only when the plan leans on it. |
| `add hiddenLabel` | The code or ticket uses another word for an existing concept. |
| `propose concept` | A new noun the plan needs with no concept. With no glossary, every domain term is this, written `new in <scheme you'd expect>` (or `new in new`). |
| `reconcile` | The plan needs a meaning that conflicts with an accepted concept. |

Sources: the spec's Terms rows (re-matched against the current glossary, since `/ubiquitous-language` may have run since), new entity, field, state, and event names in the phases, and hidden labels in the code the plan touches. If nothing qualifies, write "None: every term is in the glossary."

Handoff, when the user chooses it at Step 8 (rows whose action isn't `none`; the first word is the scheme when they share one, `new` without a glossary):

```
Skill(skill: "ubiquitous-language", args: "billing — terms from the plan plans/2026-12-16-eng-2310-two-reviewer-approval.md:
- Reviewer → new in billing — propose concept — a finance user who approves or rejects a Purchase Request (Phase 1)
- approval status → new in billing — propose concept — pending, approved, or rejected on a Purchase Request (Phase 1)")
```
