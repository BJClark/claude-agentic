---
name: local-review
description: >-
  Sets up an isolated git worktree to inspect a colleague's branch or PR locally
  without disturbing the current checkout, then offers a quick diff review or an
  optional parallel review covering security, performance, and test coverage.
  Use when checking out someone else's branch for hands-on local review (e.g.
  "review this branch locally", "check out user:feature in a worktree", "local
  review of PR"). Do not use for read-only checklist critiques without a worktree
  (use critique), watching CI/reviews on an open PR (use babysit-pr), or browser
  QA (use qa).
compatibility: Requires git; optional subagent support for parallel review lanes and Rex for extra terminal tabs.
metadata:
  category: review
  arguments: "[gh_username:branchName]"
---

# Local Review

Create an isolated git worktree for a colleague's branch without disturbing your active checkout, then run a quick or multi-lens code review.

```text
Parse user:branch → Check/create worktree → Choose mode (Quick / Multi-lens / Setup only) → Review summary
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Stay isolated** | Review only inside the new worktree—never merge, push, or alter the primary checkout. |
| **Handle existing worktrees** | If the target path already exists, offer to reuse or remove it (`git worktree remove <path>`) instead of failing blindly. |
| **Parallel optional** | Run Security / Performance / Test Coverage lenses in parallel when supported, or sequentially otherwise. |

## Workflow

### 1. Parse input & set up worktree
- **Do**: Check git branch/remotes (`git remote -v`). Parse `<username>:<branch>` and extract any ticket ID for a short folder name. Add remote if missing (`git remote add <username> git@github.com:<username>/<repo>`), run `git fetch <username>`, and run `git worktree add -b <branch> ~/wt/<repo>/<short-name> <username>/<branch>`. Copy local settings (e.g. `.claude/settings.local.json`) if present and run `make -C <worktree> setup` if a `Makefile` target exists (optional Rex `Diff`/`Shell` tabs per `../qrspi/references/rex.md`).
- **Gate**: Ask for `gh_username:branchName` if omitted.

### 2. Choose review mode
- **Gate**: Recommend based on diff size: **Quick diff review**, **Multi-lens review** (Security, Performance, Test Coverage), or **Setup only**.

### 3. Execute review
- **Artifact**: For Quick or Multi-lens, inspect `git -C <worktree> diff main...HEAD` and report findings grouped by **Critical (must fix)**, **Warning (should fix)**, **Info (consider)** (with `file:line`), and **Positive**.

## Troubleshooting
- **Worktree exists**: Offer reuse or `git worktree remove <path>`.
- **Remote fetch fails**: Check username, repo name, and SSH/network access.
- **Setup fails**: Report exact error and continue with diff review unless tests are required.
