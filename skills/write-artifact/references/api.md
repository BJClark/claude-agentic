# write-artifact API Reference

Caller contract for invoking the `write-artifact` skill via the `Skill` tool.

## Contents

- Invocation
- Args Shape
- Return Value
- Examples (generic, plan, DDD alignment, decision record)
- Known Templates
- Decision Records and Gate 1
- Template Author Contract
- Failure Modes
- Design Notes

## Invocation

```
Skill(name="write-artifact", args=<args-block>)
```

The `args` field is a single string following the shape below.

## Args Shape

```
path: <relative/path/to/output.md>
template: <template-name>
frontmatter:
  <key>: <value>
  <key>: <value>
---BODY---
<full markdown body of the artifact>
```

### Required fields

- `path:` — path relative to repository root. `{{date}}` in the path is substituted with today's date (YYYY-MM-DD).
- Body — markdown content after `---BODY---`. Must not be empty.

### Optional fields

- `template:` — name of a template in `templates/`. Defaults to `generic`. See [Known Templates](#known-templates) below.
- `frontmatter:` — YAML-shaped block of custom metadata. Values are substituted into `{{placeholder}}` tokens in the template, or appended as extra frontmatter lines if no matching placeholder exists.

### Auto-injected fields (never pass these yourself)

The fork injects these; they're available as `{{placeholder}}` in every template:

- `{{date}}` — today, YYYY-MM-DD
- `{{last_updated}}` — same as `date`
- `{{git_commit}}` — full SHA of HEAD (or `unknown`)
- `{{branch}}` — current git branch (or `unknown`)
- `{{repository}}` — basename of repository root

## Return Value

A single line of text returned to the caller. The skill runs with `background: false`, so the caller gets it in the same turn:

- Success: `Wrote 4821 bytes to thoughts/shared/plans/2026-04-12-auth-refactor.md`
- Decision record: the same, plus ` (Gate 1 passed)` or ` (Gate 1 skipped: <reason>)`
- Failure: `Error: <reason>`, or `Error: Gate 1: <problems>` for a decision record that failed validation

Check for the `Error:` prefix before proceeding. `Error:` always means no file was left at the path.

## Examples

### Generic artifact (no template)

Caller has a full markdown body ready and just needs minimal frontmatter.

```
path: research/{{date}}-billing-model-notes.md
frontmatter:
  topic: "Billing domain model"
  status: draft
---BODY---
# Billing Domain Notes

## Summary
...
```

### Plan artifact

```
path: thoughts/shared/plans/{{date}}-auth-refactor.md
template: plan
frontmatter:
  title: "Auth Refactor"
  ticket: ENG-1234
  status: draft
---BODY---
## Overview
...

## Current State
...

## Phases
...
```

### DDD alignment artifact

```
path: research/ddd/01-alignment.md
template: ddd-01-alignment
frontmatter:
  domain: Billing
  status: complete
  source: "thoughts/shared/tickets/billing-prd.md"
---BODY---
## Business Context
...

## Assumptions
- ...

## Open Questions
- ...
```

### Decision record

The caller writes the body, starting with the H1 title, plus at least the two required MADR sections. `id` is derived from the file name, so don't pass it. Optional fields (`affects`, `supersedes`, `source`, `decision-makers`, `consulted`, `informed`, `tags`) are appended only when given. Field meanings are in the ubiquitous-language skill's `references/ontology-contract.md`.

```
path: research/decisions/{{date}}-adopt-purchase-request.md
template: decision
frontmatter:
  title: Use Purchase Request for the pre-approval buyer request
  status: accepted
  decision-makers: [user]
  affects: [billing/purchase-request, fulfillment/order]
  source: research/2026-11-29-billing-techspec.md
---BODY---
# Use Purchase Request for the pre-approval buyer request

## Context and Problem Statement
"Order" was used for both the unapproved request and the approved shipment.

## Considered Options
- Purchase Request
- Order

## Decision Outcome
Chosen option: "Purchase Request", because the Billing canvas uses it.
```

## Known Templates

"Calls it" lists skills that invoke write-artifact today. "Intended for" lists skills whose artifacts match the template but that currently write the file themselves.

| Template | Calls it | Intended for | Output path pattern |
|---|---|---|---|
| `generic` | replatform-hanami (mapping) | any | caller-defined |
| `decision` | (ontology rollout: ubiquitous-language, tech-spec, create-plan, grill-me) | any skill recording a decision | `research/decisions/{{date}}-<slug>.md` or `.jeff/decisions/{{date}}-<slug>.md` |
| `research` | build-trmnl-plugin, replatform-hanami (characterization) | research-codebase | `research/{{date}}-*.md` |
| `plan` | none | create-plan, ddd-plan, iterate-plan | `plans/{{date}}-*.md` or `thoughts/shared/plans/{{date}}-*.md` |
| `pr-description` | none | describe-pr | `prs/{pr-number}_description.md` |
| `pm-build-plan` | none | pm-synthesize | `research/pm/build-plan.md` |
| `ddd-01-alignment` | none | ddd-align | `research/ddd/01-alignment.md` |
| `ddd-02-event-catalog` | none | ddd-discover | `research/ddd/02-event-catalog.md` |
| `ddd-03-sub-domains` | none | ddd-decompose | `research/ddd/03-sub-domains.md` |
| `ddd-04-strategy` | none | ddd-strategize | `research/ddd/04-strategy.md` |
| `ddd-05-context-map` | none | ddd-connect | `research/ddd/05-context-map.md` |
| `ddd-06-canvases` | none | ddd-define | `research/ddd/06-canvases.md` |

There is no `glossary-scheme` template. Glossary scheme files are YAML that `/ubiquitous-language` edits in place; a whole-file write would wipe their accumulated concepts and history notes.

## Decision Records and Gate 1

After writing a `decision` record, the fork runs the ubiquitous-language skill's checker (`scripts/ontology-check`) on that one file:

| Checker exit | Result |
|---|---|
| 0 | `Wrote … (Gate 1 passed)` |
| 1 | file removed; `Error: Gate 1: <up to 3 problems>` |
| anything else (127 if ubiquitous-language isn't installed) | file kept; `Wrote … (Gate 1 skipped: <reason>)` |

Gate 1 checks the required fields and enums, the id format and its match with the file name, list-valued fields, and the two MADR sections.

## Template Author Contract

When adding a new template file in `templates/`:

1. Include a YAML frontmatter block delimited by `---` on its own lines.
2. Include placeholders for `{{date}}`, `{{git_commit}}`, `{{branch}}` in the frontmatter (these are auto-injected).
3. Use `{{<field>}}` for any caller-provided fields. The caller passes them in the `frontmatter:` block of the args.
4. Include exactly one `{{body}}` placeholder where the caller's markdown body should appear.
5. Use `TBD` in the template wherever a required value might be absent — the fork substitutes literal `TBD` for unprovided placeholders.
6. Fixed values (e.g. `ddd_step: 1`) go directly in the frontmatter without placeholders.

## Failure Modes

The fork returns an `Error: ...` line (and leaves nothing on disk) when:

- `path:` is missing
- Body (after `---BODY---`) is empty
- `template:` names a file that does not exist in `templates/`
- `template: decision` and the path's folder isn't `decisions/`
- `template: decision` and a caller-supplied `id` differs from the file name
- `template: decision` and Gate 1 fails (the written file is removed)

The fork tolerates (substitutes `unknown`):

- Not in a git repo
- Detached HEAD
- No commits yet
- `git` binary unavailable

## Design Notes

- Why a fork? — template boilerplate and frontmatter schemas don't need to live in every caller's main context. By running in a fork, those instructions load only when this skill is invoked.
- Why no `AskUserQuestion`? — it's unavailable in subagents ([Claude Code docs](https://code.claude.com/docs/en/agent-sdk/user-input#limitations)). Writes are deterministic, so no interactivity is needed.
- Why `background: false`? — forks run in the background by default, and then the caller can't wait for the `Error:` line it is told to check.
- Why run Gate 1 here? — decision records feed every skill that reads the decision log; catching a bad record at write time is cheaper than finding it later. Only decision records are checked, because only they have a schema.
- Why return a single line? — callers' main context should not absorb the full artifact content or a long status report. One line is enough to confirm success and surface the path.
