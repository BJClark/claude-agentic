# Skill Conventions Reference

House conventions for skills in this repo, distilled from the existing skills. For what each frontmatter field actually does, see `frontmatter.md`. Where an older sibling skill differs from this file, this file reflects current Claude Code behavior.

Contents: Frontmatter shape · Tool pre-approval patterns · Current Context block · Output path conventions · AskUserQuestion patterns · Hooks · Sub-agent types · Anti-patterns

## Frontmatter shape

```yaml
---
name: create-plan                      # matches folder
description: "Creates … Use when … Triggers on '…', '…'."   # third person
model: sonnet                          # opus only for open-ended judgment or unattended writes
allowed-tools: Read, Grep, Glob, Write, Edit, Agent, AskUserQuestion
argument-hint: [ticket-id]
---
```

## Tool pre-approval patterns

`allowed-tools` pre-approves these tools for the invoking turn. It does not restrict anything.

| Skill shape | `allowed-tools` |
|---|---|
| Research-only | `Read, Grep, Glob, Bash(git log *), Bash(git diff *)` |
| Research + interaction | `Read, Grep, Glob, Agent, AskUserQuestion` |
| Research + write artifacts | `Read, Grep, Glob, Write, Edit, Agent, AskUserQuestion` |
| Full implementation | Above + the specific `Bash(...)` commands it runs (test runner, linter) |
| Recurring/unattended loop | Above + `Skill`. Load `CronCreate`/`CronDelete`/`CronList` via `ToolSearch` in the body, since they're deferred. Add `disallowed-tools: AskUserQuestion` for the unattended body. |

Use `Agent`, not `Task`. Leave out `TodoWrite` and the `TaskCreate` family, which are off by default on current models. Older skills here still list `Task`, `TodoWrite`. Don't copy that.

## Current Context block

The git context block is a house convention. Because skills here are installed globally, they get invoked from directories that aren't git repos. An unguarded command that fails there **aborts the whole skill**. Guard every line, and pre-approve every program it uses:

```
- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Last Commit**: !`git log -1 --oneline 2>/dev/null || true`
- **Modified Files**: !`git status --short 2>/dev/null || true`
```

To reference bundled files, use `${CLAUDE_SKILL_DIR}/references/x.md` rather than a relative path. User input is the arguments placeholder (`$ARGUMENTS`, or named `arguments`).

## Output path conventions

| Artifact type | Path |
|---|---|
| Plans | `thoughts/shared/plans/YYYY-MM-DD-description.md` |
| Research | `research/YYYY-MM-DD-topic.md` |
| DDD artifacts | `research/ddd/NN-name.md` |
| PR descriptions | `prs/{number}_description.md` |
| Tickets | `thoughts/shared/tickets/ENG-xxxx.md` |
| Loop state | `thoughts/shared/[domain]/[skill]-[id].md` |
| Eval workspaces | `~/.cache/skill-evals/[skill]-workspace/` (never inside `skills/`, never under `/tmp`) |

## AskUserQuestion patterns

Use AskUserQuestion for decisions, not questions printed as plain text. A plain-text question ends the turn, which drops the skill's tool pre-approvals and model override. An AskUserQuestion answer comes back as a tool result, so it most likely keeps them. The docs don't confirm this.

It's unavailable in subagents, so a skill that asks questions must not set `context: fork`.

**Good**: options tailored to what was actually found.
```
Get decision using AskUserQuestion:
- **Approach**: Which design pattern fits better?
- Options should cover: Repository pattern (matches existing UserStore), Service layer (simpler but less consistent), Event-driven (most flexible but complex)
```

**Bad**: a generic "Should I proceed?" with Yes/No.

## Hooks

Hooks hold rules that must hold every time, because skill text only gets followed when Claude remembers it. Skill-scoped hooks register on invocation and last for the session:
```yaml
hooks:
  PostToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: ".claude/hooks/lint-on-save.sh"
          timeout: 30
          statusMessage: "Running lint check..."
```

## Sub-agent types

These are spawned with the `Agent` tool. See `references/ROLES.md` at the repo root for the full taxonomy.
- `scout`: finds where files and components live, and returns only paths and line numbers
- `researcher`: investigates in a stated mode: `code-investigation`, `artifact-research` (research/, plans/, .jeff/), or `web-research`
- `developer`: implements a plan phase or a scoped fix, and returns a structured report
- `qa-engineer`: executes and tests completed work
- `architect`: a design-it-twice worker that produces one alternative interface under a stated constraint

Each definition pins its own model. When a step's tier matters, pass the Agent call's `model` alias to override it, e.g. `researcher` on `haiku` for a read-only sweep. For when to fan out and which tier each worker gets, see `multi-agent.md`.

## Anti-patterns

- A description written in the imperative or first person, or one that never says when to trigger
- Unguarded `!` injection, or injected commands whose program isn't pre-approved
- Treating `allowed-tools` as a security boundary
- An "Ultrathink" header on every skill. Set `effort` only where the work warrants it.
- Shouted ALWAYS/NEVER rules without the reason behind them
- Dated instructions ("as of v2…", "the new endpoint")
- References that link to other references, or reference files over 100 lines with no table of contents
- Plain-text questions instead of AskUserQuestion, or generic yes/no options
- Everything packed into SKILL.md instead of templates/ and references/
- No baseline, so nobody knows whether the skill helps
