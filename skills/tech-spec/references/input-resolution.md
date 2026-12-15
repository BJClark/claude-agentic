# Input resolution: ticket, PR, research doc, or topic

Referenced from `SKILL.md` Step 1. You do this yourself, inline. It takes a few reads, and Steps 2–4 need the result.

## Detection order

Check `$ARGUMENTS` against these in order. The first match wins.

1. **Ticket id**: `(?i)\b[A-Z][A-Z0-9]+-\d+\b` (ENG-1234, PLAT-56, …)
2. **PR**: `^#?\d+$`, or a URL matching `github\.com/[^/]+/[^/]+/pull/(\d+)`
3. **Research doc**: ends in `.md` and the file exists
4. **Topic**: anything else

## Ticket

1. If `thoughts/shared/tickets/<ID>*.md` exists, read it as the ticket.
2. Otherwise call `mcp__claude_ai_Linear__get_issue` with the id, then `mcp__claude_ai_Linear__list_comments`. Read the last 5–10 comments, which often carry constraints added after the ticket was written.
3. If both fail, ask the user to paste the ticket. Keep the id anyway.

Take from it:

- **Title and description**: the problem statement.
- **Labels, priority, estimate**: sizing signals for Step 2.
- **Assignee**: the default owner for open questions.
- **Linked PRs**: resolve each one as below.

If the ticket is a bug, suggest `/debug-issue` before a spec, but don't block.

## PR

```bash
gh pr view <n> --json number,title,body,state,headRefName,baseRefName,files,additions,deletions,labels
```

- Title, body, and the first commit message give the problem statement.
- Run the ticket regex on `headRefName`. If it finds an id, resolve that ticket too and treat the ticket as authoritative. Use the PR as evidence of current progress.
- `files`, `additions`, and `deletions` give scope and blast radius for Step 2 and the Step 4 briefs.
- `MERGED` or `CLOSED` means the PR is context, not the target. Warn the user and confirm direction.
- Flag it when the ticket and the PR diff disagree in scope.

## Finding the research doc

`/research-codebase` writes `research/YYYY-MM-DD-<ticket id lowercased>-<slug>.md`, so look for `research/*-<id lowercased>-*.md` (for example `research/*-eng-2310-*.md`). Exclude `*techspec*`. If several match, take the newest. With no ticket, a doc whose `topic:` frontmatter matches is a candidate; mention it and use it if the user agrees.

When the input *is* a research doc, its frontmatter `ticket:` gives the ticket. Resolve it as above.

Read the doc in full. What it gives the later steps:

- **Summary and Detailed Findings**: current behaviour, used for the scoping draft and to anchor candidates.
- **Architecture → Recorded decisions**: decision ids it already found. Cross-check them with what you load.
- **Executable Specification Surface**: hand it on in the Step 9 handoff, since `/create-plan` plans spec-first from it.
- **Terminology observed**: candidate rows for the spec's Terms section. Re-match them against the current glossary, because a doc written before the glossary existed marks every row `new`.
- **Open Questions**: inputs to the scoping brief.

Research docs describe and don't propose, so there are no seed approaches. Candidates come from Step 4.

## Topic

Nothing to fetch. Warn once:

> Without a ticket or PR I'm working from your prose alone. Specs grounded in a ticket inherit its scope, acceptance criteria, and discussion. If one exists, give me its id.

Then proceed.

## What to carry forward

Keep these in mind; you don't need to write them out:

- `source`: ticket, pr, ticket+pr, research-doc, or topic
- `ticket_id` and `pr_number`, each or null
- the problem text
- scope signals: files, labels, priority, size hint
- `research_doc`: the path or null
- the prior specs found and their `decision:` ids
- the warnings to brief
