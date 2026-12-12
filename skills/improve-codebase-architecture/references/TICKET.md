# Ticket handoff

The ticket body, labels, and the calls that create it. This skill composes the body; the linear skill creates the issue (it knows the workspace, team, priority, and label ids), and improve-issue enriches it.

## Contents
- Decision records
- Ticket body
- Labels
- Calls, in order
- Draft fallback

## Decision records

One write-artifact call per record. `{{date}}` is filled in by write-artifact and the id is the file name. Use the decisions folder found in Step 1.

A rejection:
```
Skill(skill: "write-artifact", args: "path: research/decisions/{{date}}-deepen-intake-module.md
template: decision
frontmatter:
  title: Deepen the Purchase Request intake module
  status: rejected
  decision-makers: [user]
  affects: [billing/purchase-request]
  source: src/billing
---BODY---
# Deepen the Purchase Request intake module

## Context and Problem Statement
An architecture review of src/billing proposed collapsing IntakeHandler, OrderBuilder, and OrderValidator into one deep intake module.

## Decision Outcome
Rejected: intake is being replaced by the partner API import (ENG-2201), so deepening it now is wasted work. Revisit if that replacement is cancelled.")
```

An accepted grill choice has the same shape with `status: accepted`, a **Considered Options** list, and `source` set to the saved draft's path, or the scope path when no draft is saved (the usual case with **Create a ticket**). Leave `affects` out when no glossary concept is involved. Check every reply: `Error:` means no file was written.

## Ticket body

```markdown
# Deepen <domain name> — <one-line move, e.g. "collapse ApprovalClient and ApprovalService into the Purchase Request aggregate">

## Problem
<current shallow shape, one or two sentences, with file paths>

## Before / After
<before_mermaid>
<after_mermaid, updated to match the grill and any design-twice choice>

## Proposed shape
<the deep module's interface: names only, no types; the chosen design-twice interface if one ran>

## Dependency category and testing
<category and its ticket language from DEEPENING.md; which old tests become waste>

## Wins
<the candidate's wins bullets, verbatim>

## Risk and reversibility
<from the candidate, corrected by the grill>

## Grill outcomes
| Resolved | Deferred | New open questions |
|---|---|---|
<one row per item, decision ids where recorded>

## Decisions
- `<decision id>` — <title> (recorded in this run)
- `<decision id>` — <title> (prior decision this ticket relies on)
- <candidate title> — not recorded (a grill decision candidate the user didn't select)

## Referenced artifacts
<canvas paths, glossary concept ids, rejected decisions that shaped the candidate>
```

Keep prose short; the diagrams and bullets carry the weight. Use the project glossary's prefLabels for every domain name and the arch terms for every shape word. If the grill changed the shape, update the after diagram and say so in one line rather than shipping a stale picture.

## Labels

- **Strength**: `arch:strong`, `arch:worth-exploring`, or `arch:speculative`.
- **Dependency category**: `dep:in-process`, `dep:local-substitutable`, `dep:ports-adapters`, or `dep:true-external`.

The linear skill creates them if the workspace doesn't have them.

## Calls, in order

1. Decision records (already written in Step 6 before the body was composed, so the body can cite them).
2. The linear skill, with the title, the body, and the labels:
   ```
   Skill(skill: "linear", args: "create ticket — title: <title>; labels: arch:strong, dep:in-process; body:
   <the full ticket body>")
   ```
   It asks for workspace, team, and priority itself. Read the new identifier (for example `ENG-2310`) from its result.
3. The improve-issue skill on that identifier: `Skill(skill: "improve-issue", args: "ENG-2310")`.
4. If the user chose `/tech-spec` instead, skip 2–3 and call `Skill(skill: "tech-spec", args: "<draft path>")` after saving the draft below.

## Draft fallback

When the user picks "save a draft", when `/tech-spec` is next, or when the linear skill fails, write the same body to `research/YYYY-MM-DD-arch-<slug>.md` with frontmatter `kind: arch-candidate`, `status: draft`, `strength`, `dependency_category`, and `decisions: [<ids>]`. Print the path. On a Linear failure, also say which step failed so the user can retry it with the saved body.
