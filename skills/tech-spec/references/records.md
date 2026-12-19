# Records: the spec, its decision, terms, and the glossary handoff

Referenced from `SKILL.md` Steps 6, 8, and 9. Field rules for decision records and glossary concepts are in the ubiquitous-language skill's `references/ontology-contract.md`; this file only shows how tech-spec fills them.

## Contents

1. Spec args
2. Decision args
3. Superseding an older spec
4. Terms introduced/changed
5. Glossary handoff

## 1. Spec args

`{{date}}` is filled in by write-artifact, which also injects `date`, `last_updated`, `git_commit`, `branch`, and `repository`. Don't pass those. The frontmatter keys below are appended in order. Call `Skill(skill: "write-artifact", args: <this block>)`:

```
path: research/{{date}}-techspec-two-reviewer-approval.md
template: generic
frontmatter:
  kind: tech-spec
  topic: two-reviewer-approval
  status: approved
  decision: 2026-12-13-two-reviewer-approval
  chosen_approach: Second approval on the Purchase Request state machine
  chosen_by: user
  ticket: ENG-2310
  pr: null
  research_doc: research/2026-12-12-eng-2310-purchase-request-approval.md
  supersedes: null
  superseded_by: null
  amends: null
  complexity: standard
  complexity_auto: standard
  complexity_overridden_by: null
  critique_run: 2026-12-13
  critique_findings: "{ blockers: 0, material: 2, polish: 3 }"
  critique_resolution: material applied; polish applied
  linear_synced: null
---BODY---
# Tech Spec: Two Reviewers for large Purchase Requests
...
```

Quote a value that contains `: ` or starts with `{` or `[`. The body is the template from `## Problem` down, scaled to the size.

## 2. Decision args

Same date and slug as the spec, so the two sort together. `status` follows the spec: `approved` → `accepted`, `draft` → `proposed`. `decision-makers` is `[user]` only when a person made the choice, else `[claude]`. Call `Skill(skill: "write-artifact", args: <this block>)`:

```
path: research/decisions/{{date}}-two-reviewer-approval.md
template: decision
frontmatter:
  title: Two-Reviewer approval runs on the Purchase Request state machine
  status: accepted
  decision-makers: [user]
  affects: [billing/purchase-request]
  source: research/2026-12-13-techspec-two-reviewer-approval.md
---BODY---
# Two-Reviewer approval runs on the Purchase Request state machine

## Context and Problem Statement
ENG-2310: Purchase Requests over $10,000 need a second Reviewer before approval. Where does the second approval live, and how is it recorded?

## Considered Options
- Second approval on the Purchase Request state machine
- Separate Approval Service with its own approvals table (would supersede 2026-11-30-approval-state-on-purchase-request)

## Decision Outcome
Chosen option: "Second approval on the Purchase Request state machine", because it keeps approval state where the accepted decision 2026-11-30-approval-state-on-purchase-request put it and adds no service.

### Consequences
- Good: one aggregate owns the whole approval history.
- Bad: the state machine grows two states; the plan must migrate in-flight requests.

## More Information
Tech spec: research/2026-12-13-techspec-two-reviewer-approval.md
```

- `affects`: concept ids from the label table that this choice settles. Leave it out when none apply (no glossary, or a purely technical choice).
- Superseding: add `supersedes: [<old decision id>]`.
- The reply is one line. `Wrote … (Gate 1 passed)` means done. `Error: …` means nothing was written. The usual causes are a status outside `proposed | accepted | rejected | deprecated | superseded`, a title with an unquoted `: `, or a missing section. Fix it and resend once.

## 3. Superseding an older spec

Only after both new files are written:

- **Old spec**: in the frontmatter, set `status: superseded` and `superseded_by: <new spec path>`. Under the `# Tech Spec:` title, add `> Superseded by <new spec path> (<date>).` Leave the rest as it was.
- **Old decision** (the id in the old spec's `decision:`): change only the `status:` line to `superseded`. Never edit its reasoning. The new record's `supersedes` carries the link.
- If the old spec has no `decision:`, there's nothing to supersede in `research/decisions/`. Say so in the new decision's More Information.

## 4. Terms introduced/changed

This section is the spec's last before Handoff. It has one row per domain noun the design introduces or uses differently from the glossary. Use the same row format as grill-me and research-codebase, so `/ubiquitous-language` can take the rows as they are:

```
- <term as written in the spec> → <concept id | new in <scheme>> — <action> — <one-line meaning> (<where in the spec>)
```

| Action | When |
|---|---|
| `none` | The term is a prefLabel or altLabel and means the same thing here. List it only when the design leans on it. |
| `add hiddenLabel` | The code or ticket uses another word for an existing concept. Record the word to avoid. |
| `propose concept` | A new noun the design needs that has no concept. With no glossary, every domain term is this, written `new in <scheme you'd expect>` (or `new in new`); `/ubiquitous-language` adds it as `status: proposed`. |
| `reconcile` | The spec needs a meaning that conflicts with an accepted concept or a research doc's Terminology row. |

Where they come from:

- Component and entity names in Step 6 that aren't in the label table.
- Words in the ticket or code that are hidden labels.
- The research doc's **Terminology observed** rows whose action isn't `none`, re-matched against the current glossary. A research doc written before the glossary existed shows every row as `new`; re-match those rows rather than copying them.

The spec body uses prefLabels throughout. A hidden label appears only inside code spans (`OrderBuilder`) or in these rows.

## 5. Glossary handoff

If the user chooses it at Step 9, pass the rows whose action isn't `none`. The first word is the scheme when every row belongs to one. Use `new` when there's no glossary.

```
Skill(skill: "ubiquitous-language", args: "billing — terms from the tech spec research/2026-12-13-techspec-two-reviewer-approval.md:
- Reviewer → new in billing — propose concept — a finance user who approves or rejects a Purchase Request (Components)
- order → billing/purchase-request — add hiddenLabel — code name for a Purchase Request in OrderBuilder (Data)")
```
