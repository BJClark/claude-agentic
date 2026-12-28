---
name: commit
description: >-
  Creates clean, atomic git commits grouped by purpose after presenting exact
  file lists and imperative commit messages for explicit user approval, with no
  AI attribution or Co-Authored-By trailers. Only run when explicitly requested
  by the user. Use when the user asks to commit session changes (e.g. "commit
  these changes", "run /commit"). Do not use for writing PR descriptions (use
  describe-pr) or watching CI (use babysit-pr).
compatibility: Requires git.
metadata:
  category: git
  invocation: manual
---

# Commit Changes

Create atomic, human-authored git commits for the current session's changes after explicit user approval of exact files and commit messages.

```text
Inspect status & diff → Group into atomic commits → Confirm plan → Stage by path & commit → Verify log
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Explicit approval first** | Always show exact file paths and commit message(s) and wait before staging or committing. |
| **No AI attribution** | Never add `Co-Authored-By`, `"Generated with ..."`, or any AI attribution trailers. |
| **Stage explicitly** | Pass explicit file paths to `git add`—never `git add -A` or `git add .`. |

## Workflow

### 1. Inspect working tree
- **Do**: Run `git status` and `git diff` alongside session context; decide whether changes form one commit or multiple logical, atomic commits.

### 2. Draft & confirm commit plan
- **Do**: For each commit, list exact file paths and write an imperative commit message explaining *why*, not just *what*.
- **Gate**: Ask: *"I plan to create [N] commit(s) with these changes. Shall I proceed?"* Wait for confirmation.

### 3. Execute & verify
- **Do**: Run `git add <file1> <file2> ...`, commit with the approved message(s), and show `git log --oneline -n <N>`.
