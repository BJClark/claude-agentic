---
name: critique
description: >-
  Critiques a file, diff, PR, or proposed approach against a 33-principle
  checklist (conventions, domain language, DDD, structure, events vs callbacks,
  performance, recurring root causes, and design-doc framing) and writes a
  structured findings artifact without modifying code or prescribing patches.
  Use when asking whether code or a design is idiomatic before or during review
  (e.g. "critique this file", "review this approach", "is PR #518 idiomatic",
  "check my structure"). Do not use for setting up a git worktree (use
  local-review), deep-module refactor proposals (use
  improve-codebase-architecture), or browser QA (use qa).
compatibility: Uses git; optional gh CLI for reviewing GitHub PRs by number or URL.
metadata:
  category: review
  arguments: "[file-path | PR-url | #PR-num | approach description]"
  execution: isolated
  recommended-tier: high
---

# Critique

Apply the 33-principle checklist in [references/principles.md](references/principles.md) read-only to code, a diff, a PR, or a proposed approach, and emit a structured findings artifact for downstream planning.

```text
Detect mode → Gather evidence → Filter principles by stack → Walk checklist
  → Always write artifact (even 0 findings) → Return 5-line handoff summary
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Read-only on code** | Never edit source, config, or tests—write only to `thoughts/critique/` (fallback `.claude/critique/`). |
| **No patches or fix plans** | Describe `desired shape` in prose only—no code diffs, no fix plans (`create-plan` owns fixes). |
| **Always write artifact** | Save the markdown file even with zero findings; it is the handoff contract. |
| **Anchored findings only** | Drop any finding without `location` (`file:line`, diff hunk, or paragraph #). Include **Strengths**. |
| **Severity rubric** | `must-fix` (correctness/safety/data risk: N+1 on hot path, reach-through past aggregate root, missing FK/`NOT NULL`/unique) · `should-fix` (idiom/maintainability: service where concern fits, verb-shaped action, boolean vs record) · `consider` (stylistic/long-term: callback→event, primitive→value object). |

## Workflow

### 1. Detect mode & gather evidence
Check disk existence first:
| Input shape | Mode | Evidence |
|---|---|---|
| Existing path | `advise-on-file` | Read target + 1–2 sibling files; search callers only if needed |
| `#<num>` or PR URL | `review-pr` | `gh pr diff <n>` + `gh pr view <n> --json title,body,headRefName` |
| Empty / omitted | `review-branch` | `git diff <main\|master>...HEAD` |
| Prose | `advise-on-approach` | Provided text directly |

### 2. Filter principles & walk checklist
- **Do**: Read [references/principles.md](references/principles.md) in full. Keep `general`; add `web`, `rails`, or `rails-runtime` only when matching stack evidence exists. Record every evidenced finding (`id`, `location`, `violation` without `"you should"`, prose `desired shape`, `severity`) plus genuine **Strengths**. Collapse only exact duplicates.

### 3. Write artifact & return 5-line summary
- **Artifact**: `mkdir -p` `thoughts/critique/` (if `thoughts/` exists, else `.claude/critique/`) and populate [templates/critique-template.md](templates/critique-template.md) as `<YYYY-MM-DD-HHMM>-<slug>.md` (with `counts` + `Strengths`).
- **Return exactly 5 lines**:
```text
Critique saved: <path>
Target: <target>
Findings: <N must-fix, M should-fix, K consider>
Top issue: <one-liner on most material finding, or "no material findings">
Next: run create-plan or implement-plan against <path>
```
*(Subagents unable to invoke skills can read [references/principles.md](references/principles.md) directly.)*
