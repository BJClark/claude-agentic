# Grill outputs

Formats for what grill-me hands back or writes. Keep the headings exactly as shown: improve-codebase-architecture parses Resolved / Deferred / New open questions.

## Contents
- Drift rows
- Grill Outcomes section (standalone)
- Findings block (orchestrated)
- Decision record args
- Glossary handoff args

## Drift rows

One line per vocabulary finding:

```
- <term in artifact> → <concept id or "new in <scheme>"> — <action> — <one-line meaning>
```

`<action>` is one of:
- `none`: the term is already a `hiddenLabel` (or `altLabel`) of that concept; the artifact just needs the `prefLabel`.
- `add hiddenLabel`: a new avoid-word for an existing concept.
- `propose concept`: a term the glossary lacks; `/ubiquitous-language` adds it as `status: proposed` in the named scheme.
- `reconcile`: a canvas and the glossary disagree, or a canvas term is missing from the glossary.

Example:
```
- order → billing/purchase-request — none — a buyer's request to purchase, before approval
- Approval Hold → billing/purchase-request — add hiddenLabel — the pending-approval state of a Purchase Request
- Reviewer → new in billing — reconcile — a finance user who approves or rejects Purchase Requests (canvas term missing from billing.yml)
```

## Grill Outcomes section (standalone)

Appended to the artifact, or the body of `research/YYYY-MM-DD-grill-<slug>.md`:

```markdown
## Grill Outcomes (YYYY-MM-DD)

### Resolved
- **<decision-id>**: <answer>. *Via user | code `file:line` | decision `<id>` | canvas `<path>#<context>` | glossary `<concept id>`.* Recorded as decision `<new id>`.

### Deferred
- **<decision-id>**: <reason>. Forcing function: <before /create-plan, by branch cut, ...>.

### New open questions
- **<decision-id>**: <question>. Recommended: <answer>.

### Vocabulary drift
<drift rows>

### Strategic conflicts
- **<decision-id>**: conflicts with <decision id | canvas path | hypothesis id>. Resolution: <kept / superseded by `<new id>` / deferred>.

### Amendments
- <section or line of the artifact>: <the edit an answer requires, e.g. "Proposed approach step 2: drop ApprovalService; approval is a state machine on the Purchase Request aggregate (decision 2026-11-30-approval-state-on-purchase-request)">
```

Omit empty sections. "Recorded as decision" appears only on items that became records. Mark items the user waved through with `chosen by: claude`.

## Findings block (orchestrated)

Returned as the final output; nothing is written. Keep every heading, writing `(0)` and no bullets when a section is empty: callers look for the headings by name.

```markdown
## Grill findings for <artifact>

### Resolved (N)
- <decision-id> — chosen: <answer> (via user | via code: <file:line> | via decision: <id> | via canvas: <path> | via glossary: <concept id>)

### Deferred (N)
- <decision-id> — reason: <one line>, forcing function: <one line>

### New open questions (N)
- <decision-id> — <question>, recommended: <answer>

### Vocabulary drift (N)
<drift rows>

### Strategic conflicts (N)
- <decision-id> — conflicts with: <decision id | canvas path | hypothesis id>, resolution: <one line>

### Decision candidates (N)
- <decision-id> — <title> — affects: [<concept ids>] — why durable: <one line>

### Amendments (N)
- <section or line of the artifact> — <the edit an answer requires>
```

The caller decides whether to record the candidates, with the decision-record args below.

## Decision record args

Call `Skill(skill: "write-artifact", args: ...)` once per selected candidate. `{{date}}` is filled in by write-artifact; the id is the file name. Leave out `affects` when the choice settles no glossary concept, and add `supersedes: [<old id>]` when it replaces a record.

```
path: research/decisions/{{date}}-rejected-purchase-request-is-terminal.md
template: decision
frontmatter:
  title: A rejected Purchase Request is terminal
  status: accepted
  decision-makers: [user]
  affects: [billing/purchase-request]
  source: research/2026-12-01-approval-flow-techspec.md
---BODY---
# A rejected Purchase Request is terminal

## Context and Problem Statement
The approval-flow spec left open whether a rejected Purchase Request can be edited and resubmitted. Resubmission changes the aggregate's state machine and the audit trail.

## Considered Options
- Rejected is terminal; the Customer starts a new Purchase Request (may clone the old one)
- Rejected can be edited and resubmitted

## Decision Outcome
Chosen option: "Rejected is terminal", because it keeps one approval history per Purchase Request and Reviewers never re-review a changed request under an old id.
```

The reply is one line. `Wrote … (Gate 1 passed)` means done; `Error: …` means no file was written.

## Glossary handoff args

```
Skill(skill: "ubiquitous-language", args: "billing — drift from the grill of research/2026-12-01-approval-flow-techspec.md:
- Approval Hold → billing/purchase-request — add hiddenLabel — the pending-approval state of a Purchase Request
- Reviewer → new in billing — reconcile — a finance user who approves or rejects Purchase Requests (canvas term missing from billing.yml)")
```

Pass only rows whose action isn't `none`. The first word is the scheme when every row belongs to one; otherwise leave it out.
