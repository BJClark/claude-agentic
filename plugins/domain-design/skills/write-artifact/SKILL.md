---
name: write-artifact
description: >-
  Writes one structured markdown artifact (research doc, plan, MADR decision
  record, PR description, DDD canvas, or PM build plan) from a named template,
  injecting git branch, commit, repository, and date frontmatter, and runs Gate
  1 ontology checks on decision records before reporting success. Returns a
  single line starting with Wrote or Error:. Use when persisting a templated
  markdown file under research/, research/decisions/, plans/, or prs/ (e.g.
  "record this decision", "write the decision record", "save from template").
  Do not use for researching the codebase (use research-codebase) or editing
  glossary YAML schemes (use ubiquitous-language).
compatibility: Uses git, date, and ../ubiquitous-language/scripts/ontology-check (optional for Gate 1).
metadata:
  category: planning
  arguments: "[structured args block; see references/api.md]"
  execution: isolated
---

# Write Artifact

Persist one markdown file from a named template with git metadata auto-injected, returning a single machine-readable status line (`Wrote ...` or `Error: ...`).

```text
Gather git/date → Parse args & validate path → Load template → Assemble frontmatter + verbatim body
  → Write file → Gate 1 check (decision records only; delete on fail) → Return 1 line
```

## Rules & Inline Gate 1 Contract

Full syntax, templates, and worked examples live in [references/api.md](references/api.md). Never violate these invariants:

| Rule | Exact Contract / Why |
|---|---|
| **One-line return** | Return **exactly one line** starting with `Wrote` or `Error:`—no preamble or extra commentary. |
| **Clean failure** | Validate before writing, and `rm -f <path>` if Gate 1 fails so `Error:` never leaves an invalid file on disk. |
| **Verbatim body** | Replace `{{body}}` once—never reword, reorder, or scan the body for `{{...}}` placeholders. |
| **No interaction** | Run non-interactively; never ask questions or guess missing fields beyond `TBD`. |
| **YAML title quoting** | Double-quote `title` (escaping inner `"`) if it contains `: `, ` #`, or starts with a quote. |
| **Decision constraints** | `template: decision` requires parent folder named `decisions` (`research/decisions/` or `.jeff/decisions/`), `id` = filename stem (error on mismatch), `status` in `proposed \| accepted \| rejected \| deprecated \| superseded`, and headings `## Context and Problem Statement` + `## Decision Outcome`. |
| **No glossary template** | Never write `glossary-scheme`—`ubiquitous-language` edits YAML schemes in place. |

## Workflow

### 1. Gather metadata
- **Do**: Capture branch (`git branch --show-current`), commit (`git rev-parse HEAD`), repo root basename (`git rev-parse --show-toplevel`), and date (`date +%Y-%m-%d`). Fall back to `unknown` / `.` outside a git repo.

### 2. Parse args & validate path
- **Do**: Split on the first line reading exactly `---BODY---`. Missing `path:` → `Error: missing required 'path:' field`. Empty body → `Error: empty body`. Default `template` to `generic`. Substitute `{{date}}` in `path` relative to repo root, and enforce decision-record folder + `id` rules above.

### 3. Load template & assemble
- **Do**: Read `templates/<template>.md` (missing → `Error: unknown template '<name>'`). Fill `{{key}}` from metadata or caller frontmatter (`TBD` if absent; no raw `{{...}}` left). Apply title quoting, append extra caller keys (`affects`, `supersedes`, `source`, `decision-makers`, `consulted`, `informed`, `tags`) before closing `---`, and insert `{{body}}` verbatim.

### 4. Write & run Gate 1 (decisions only)
- **Do**: `mkdir -p` parent directory and write the file. For `template: decision`, run `../ubiquitous-language/scripts/ontology-check <path>`:

| Exit code | Action |
|---|---|
| `0` | Keep file; append ` (Gate 1 passed)` |
| `1` | `rm -f <path>`; return `Error: Gate 1: <up to 3 problem lines joined with '; '>` |
| Other (e.g. `127`) | Keep file; append ` (Gate 1 skipped: <first line or 'checker not found'>)` |

### 5. Return
- Emit exactly one line: `Wrote <bytes> bytes to <relative-path>` (+ Gate 1 suffix for decisions) or `Error: <reason>`.

## Troubleshooting
- **`Gate 1: status: 'TBD'`**: Caller omitted `status`; resend with an allowed decision status enum.
- **`Gate 1: missing MADR section`**: Body must include `## Context and Problem Statement` and `## Decision Outcome`.
- **`Gate 1: YAML error`**: Quote any non-`title` frontmatter value containing `: ` or starting with a quote.
