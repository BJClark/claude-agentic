---
name: babysit-pr
description: >-
  Monitors an open GitHub PR end-to-end: runs initial QA, watches CI checks,
  auto-fixes whitelisted trivial lint/format failures, dispatches scoped code
  fixes for bot review comments, escalates human decisions, and polls until
  mergeable. Use when an open PR needs ongoing shepherding to green (e.g.
  "babysit PR #412", "watch this PR to merge", "shepherd PR to green"). Do not
  use for writing the PR description (use describe-pr), setting up a local
  review worktree (use local-review), or one-shot checklist critique (use
  critique).
compatibility: Requires git and gh CLI. Recurring polling and automated goals use host scheduling capabilities when available.
metadata:
  category: review
  arguments: "[pr-url-or-number] [cycle?]"
  recommended-tier: high
---

# Babysit PR

Shepherd an open pull request from initial QA to merge-ready while keeping the user in control of anything substantive. Every pushed commit carries the user's name.

```text
Cycle 1: Normalize PR → Freeze scope_files → Initial QA* → Diff & route events → Schedule*
Cycle N: Load artifact → Fetch live state → Diff vs last cycle → Route events → Terminal?
         (*optional when ticket ID / host scheduler available)
```

## Rules & Inline Contracts

Detailed branching, bot detection, and prompt templates live in [references/cycle-logic.md](references/cycle-logic.md):

| Rule | Exact Contract / Why |
|---|---|
| **Never reply in user's voice** | Never run `gh pr comment`, `gh pr review --comment`, or approve/request changes. Only `gh pr merge` (after explicit confirmation) and scoped `git commit` + `git push` are allowed. |
| **Freeze `scope_files`** | Record `gh pr diff <n> --name-only` on cycle 1. Any bot-driven edit outside `scope_files` returns `status: off-topic` and escalates instead of pushing. |
| **No direct source edits** | Delegate code fixes to a `developer` role; orchestrator edits only `thoughts/shared/prs/babysit-<n>.md`. |
| **Auto-run whitelist only** | Only detected lint/format autofixes and sequential, scope-frozen bot code-change comments run without asking. Everything else asks first. |
| **Anti-loop ledger** | Track every bot `comment-id` in the dispatch ledger; after 2 dispatches on the same comment, stop auto-dispatching and escalate. |

## Workflow

### 1. Mode detection & normalize PR
- **Do**: If input ends with `cycle`, jump to **Step 3**. Otherwise run `gh pr view <input> --json number,url,title,headRefName,baseRefName,state,mergeable,mergeStateStatus`. (If empty, check current branch or list open PRs and ask.)
  - `MERGED` / `CLOSED` → report finished and stop immediately (no schedule, no edits).
  - `"no default remote"` → tell user to run `gh repo set-default` and stop.
- Re-attach if `thoughts/shared/prs/babysit-<n>.md` exists (skip scope freeze & Step 2). Else create it with `scope_files`, `cron_job_id`, cycle log, and `Bot dispatch ledger` table.

### 2. Initial QA (new babysit with ticket ID)
- **Do**: Extract ticket ID from `headRefName` (if absent, ask: supply ID / skip QA / cancel). Invoke `qa` and append `## QA Result`. If blockers exist, ask continue / pause / abort.

### 3. Run one cycle
- **Do**: Run `gh pr view <n> --json mergeable,mergeStateStatus,reviewDecision,statusCheckRollup,reviews,commits,comments,state` and `gh pr checks <n> --json name,state,conclusion,link`. Diff against the last cycle block (cycle 1 treats all unresolved threads/failures as new). Route via [references/cycle-logic.md](references/cycle-logic.md):
  - **CI red (trivial autofix)** → run detected autofix, commit `"fix: ... (babysit-pr)"`, push.
  - **CI red (non-trivial)** or **merge conflict** → ask user before acting.
  - **Bot code-change comment** → check ledger (`dispatches < 2`), dispatch `developer` sequentially.
  - **Human code-change comment** → confirm approach with user, then dispatch `developer`.
  - **Prose reply needed** → log under `### Needs your reply`; never reply on GitHub.
  - **Mergeable** → go to **Step 5**.
- **Artifact**: Append idempotent cycle block to `thoughts/shared/prs/babysit-<n>.md`.

### 4. Schedule next cycle (if host supports scheduling)
- **Do**: Skip on `cycle` re-entry with active job. On cycle 1, schedule `*/17 * * * *` (off-minute interval avoids API pile-ups; note typical 7-day expiry) invoking `babysit-pr <n> cycle`. After 3 consecutive quiet cycles, ask to back off to `*/47 * * * *`, keep, pause, or stop. Without a scheduler, remind the user to re-run manually.

### 5. Terminal handling
- **Mergeable**: Ask merge strategy (`squash` / `rebase` / `merge` / self-merge / wait). Run `gh pr merge` only after explicit approval.
- **Merged / Closed / Paused**: Cancel schedule job, append `## Final`, invoke `linear-ticket-status-sync` (`<TICKET> babysit-pr`) if ticket exists, and print one-line summary with log path.

## Troubleshooting
- **Autofix command not detected**: Do not guess—ask user to supply it, treat as non-trivial, or skip.
- **Developer returns `blocked` / `off-topic`**: Surface exact reason and ask retry / manual / defer / pause.
- **Duplicate scheduled jobs**: Cancel duplicates for this PR and keep only the newest `cron_job_id`.
