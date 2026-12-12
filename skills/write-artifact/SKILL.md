---
name: write-artifact
description: "Writes a markdown artifact (research doc, plan, decision record, PR description, DDD canvas, PM build plan) from a named template with auto-injected frontmatter (date, git commit, branch, repository), and checks decision records against the glossary contract (Gate 1) before reporting success. Use when a skill needs to persist a structured markdown file, especially a MADR decision record under research/decisions/. Triggers on 'record this decision', 'write the decision record', 'save the research doc', 'persist the DDD alignment', 'emit a PR description'."
model: sonnet
context: fork
background: false
allowed-tools: Read, Write, Bash(git *), Bash(mkdir *), Bash(date *), Bash(basename *), Bash(${CLAUDE_SKILL_DIR}/../ubiquitous-language/scripts/ontology-check *), Bash(rm -f research/decisions/*), Bash(rm -f .jeff/decisions/*)
argument-hint: [args block, see references/api.md]
---

# Write Artifact

Writes one markdown file from a template, with git metadata injected, and returns one line to the calling skill. Two promises hold on every call: the result is a single line starting `Wrote` or `Error:`, and `Error:` means nothing is left on disk. Decision records are checked with Gate 1 before success is reported, because an invalid record silently breaks every skill that reads the decision log.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || echo unknown`
- **Commit**: !`git rev-parse HEAD 2>/dev/null || echo unknown`
- **Repository root**: !`git rev-parse --show-toplevel 2>/dev/null || echo .`
- **Date**: !`date +%Y-%m-%d 2>/dev/null || echo unknown`

## Process

The args shape, every template, and worked examples are in [references/api.md](references/api.md). Read it when an argument looks unusual.

### 1. Parse args

Split the input on the first line that is exactly `---BODY---`. Before it: `path:` (required), `template:` (optional, default `generic`), and an optional `frontmatter:` block of two-space-indented `key: value` lines. After it: the body, kept verbatim. Missing `path:` → `Error: missing required 'path:' field`. Empty body → `Error: empty body`.

### 2. Resolve the path

Replace `{{date}}` in `path` with today's date from Current Context, and treat the path as relative to the repository root. `repository` is the basename of the repository root.

For `template: decision` only:
- The parent folder must be named `decisions` (`research/decisions/` or `.jeff/decisions/`). Otherwise → `Error: decision records must be written under a decisions/ folder`.
- `id` is the file name without `.md`. If the caller passed an `id` that differs → `Error: id '<given>' must match the file name '<derived>'`. Use the derived value as `id`.

### 3. Load the template

Read `${CLAUDE_SKILL_DIR}/templates/<template>.md`. If it doesn't exist → `Error: unknown template '<name>'`. There is no `glossary-scheme` template: glossary scheme files belong to `/ubiquitous-language`, which edits them in place.

### 4. Assemble

In this order:
1. Each `{{key}}` other than `{{body}}`: `date`, `last_updated` (today), `git_commit`, `branch`, `repository` come from Current Context; any other key comes from the caller's frontmatter; a key with no value becomes the literal `TBD`. Never leave a raw `{{...}}`. A `title` that contains `: ` or ` #`, or starts with a quote, goes in double quotes with any inner `"` escaped, so a title like `Purchase Request: one status` stays valid YAML.
2. Caller frontmatter keys the template has no placeholder for go on their own lines just before the closing `---`, in the order given. Optional decision fields (`affects`, `supersedes`, `source`, `decision-makers`, `consulted`, `informed`, `tags`) arrive this way, so an omitted one is simply absent rather than `TBD`.
3. Replace `{{body}}` once with the body. Don't scan the body for placeholders.

### 5. Write

`mkdir -p` the parent folder, then write the content with the Write tool.

### 6. Gate 1 (decision records only)

Run:

```bash
${CLAUDE_SKILL_DIR}/../ubiquitous-language/scripts/ontology-check <path>
```

- Exit 0 → result suffix ` (Gate 1 passed)`.
- Exit 1 → `rm -f <path>`, then return `Error: Gate 1: <problems>`. A problem line is one that starts with the file path; drop that `<path>: ` prefix and the closing `Gate 1 FAILED` summary line, then join up to 3 with `; ` (for example `Error: Gate 1: status: 'TBD' is not one of: proposed, accepted, rejected, deprecated, superseded`). Removing the file keeps the promise that `Error:` leaves nothing behind; the caller still has its content and can resend.
- Any other exit (127 when the ubiquitous-language skill isn't installed) → keep the file; result suffix ` (Gate 1 skipped: <first line of output, or 'checker not found'>)`.

### 7. Return

Exactly one line, nothing else:
- `Wrote <bytes> bytes to <relative-path>` plus the Gate 1 suffix for decisions
- `Error: <reason>`

## Example

Input:
```
path: research/decisions/{{date}}-split-account.md
template: decision
frontmatter:
  title: Split account into Customer and User
  status: accepted
  affects: [billing/customer, identity/user]
  source: research/ubiquitous-language.md
---BODY---
# Split account into Customer and User

## Context and Problem Statement
"account" meant both the buyer organization and the login identity.

## Decision Outcome
Chosen option: split into Customer and User, because the two have different lifecycles.
```

Result: `Wrote <n> bytes to research/decisions/2026-11-29-split-account.md (Gate 1 passed)`, with `id: 2026-11-29-split-account` in the frontmatter.

## Troubleshooting

- **Gate 1 names `status`** → the caller didn't pass `status`, so it became `TBD`. Resend with one of `proposed`, `accepted`, `rejected`, `deprecated`, `superseded`.
- **Gate 1 names a missing MADR section** → the body needs `## Context and Problem Statement` and `## Decision Outcome` headings.
- **Gate 1 reports a YAML error** → a frontmatter value other than `title` contains `: ` or starts with a quote; the caller must quote it. Titles are quoted here (step 4).

## Guidelines

1. **One line back, always.** Callers keep only the return line in their context, and they check its `Error:` prefix.
2. **Deterministic.** The same input gives the same file. Don't reword, reformat, or reorder the caller's body.
3. **Fail before writing where possible.** Argument and path errors return before any write. Gate 1 failures remove the file they wrote.
4. **No interaction.** This runs as a fork with no conversation history and no AskUserQuestion. Don't ask, don't guess missing values beyond `TBD`.
