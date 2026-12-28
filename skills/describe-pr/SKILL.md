---
name: describe-pr
description: >-
  Generates and updates GitHub PR descriptions following repository templates
  from the PR diff, commit history, and verification results, saving a copy to
  prs/{number}_description.md and syncing Linear status if a ticket is in the
  branch name. Use when writing, refreshing, or filling out a pull request body
  (e.g. "write PR description", "describe PR #640", "fill out the PR body"). Do
  not use for continuously watching CI/review comments (use babysit-pr), setting
  up a local review worktree (use local-review), or drafting commit messages
  (use commit).
compatibility: Requires git and GitHub CLI (gh) with repository access; optional Linear sync.
metadata:
  category: review
  arguments: "[pr-number]"
---

# Describe PR

Generate a concise, scannable pull request description from the full diff and commit history, save it locally, update GitHub, and sync Linear when a ticket ID is in the branch name.

```text
Quick (small PR):  Load template → Read diff + commits → Save & gh pr edit → Linear sync*
Full (larger PR):  Load template → Read diff + extra context → Run checks → Save & gh pr edit → Sync*
                   (*only when a ticket ID matches the branch name)
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Template precedence** | Check `.github/pull_request_template.md` → `docs/pr_template.md` → [templates/pr-template.md](templates/pr-template.md). |
| **Explain "why"** | Highlight user impact, breaking changes, and migration notes—not just a list of touched files. |
| **Honest verification** | Tick only checks actually executed. Leave manual or unrun checks unchecked and note them for the user. |
| **Never guess a PR** | If the current branch has no open PR and no number was passed, list open PRs and ask which one. |

## Steps

### 1. Load context & template
- **Do**: Check git branch, latest commit, and modified files. Read the highest-precedence PR template found above.

### 2. Identify PR & existing draft
- **Do**: Run `gh pr view --json url,number,title,state` if no number was passed. If none exists on the branch, run `gh pr list --limit 10 --json number,title,headRefName,author` and ask. Read any existing `prs/{number}_description.md` or `thoughts/shared/prs/{number}_description.md`.

### 3. Gather diff & metadata
- **Do**: Run `gh pr diff {number}` and `gh pr view {number} --json url,title,number,state,baseRefName,commits`. Read referenced files outside the diff when context is unclear.

### 4. Analyze & run verification
- **Do**: Separate user-facing changes from internal refactors, flag breaking changes/migrations, and run available repo verification commands (leaving manual checks unchecked).

### 5. Save draft & update GitHub
- **Do**: Fill every template section concisely (problem, changes, technical notes, changelog, breaking/migration notes, verification). Save to `prs/{number}_description.md` (or `thoughts/shared/prs/{number}_description.md` if that folder is already used), then run `gh pr edit {number} --body-file <path>`.
- **Artifact**: Updated local markdown file + updated GitHub PR body (remind user of any unchecked items).

### 6. Sync Linear (if applicable)
- **Do**: If the branch name contains a ticket ID (e.g. `ENG-1234`) and Linear is configured, invoke `linear-ticket-status-sync` (`<TICKET-ID> describe-pr`).

## Troubleshooting

- **`gh: no default remote`**: Ask the user to run `gh repo set-default` and retry.
- **Verification fails or tool unavailable**: Record exact command/reason and leave the checkbox unchecked.
