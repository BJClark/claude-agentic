# Frontmatter Reference

Field semantics for Claude Code skills, checked against the [Claude Code skills docs](https://code.claude.com/docs/en/skills). When this file and the PDF guide disagree, this file wins. When this file and the live docs disagree, the docs win, so update this file.

## Contents

- Fields
- Per-turn semantics: what lapses after the user's next message
- Writing the description
- Portability outside Claude Code
- String substitutions

## Fields

| Field | Use it when | Notes |
|---|---|---|
| `name` | Always | kebab-case, at most 64 chars, and the same as the folder name. Reserved words `anthropic` and `claude` are not allowed. Defaults to the folder name if omitted. |
| `description` | Always | Third person: what it does, when to use it, trigger phrases. See "Writing the description". |
| `when_to_use` | Rarely | Appended to `description` in the listing and shares its 1,536-char cap, so it buys no extra room. It also breaks claude.ai and API uploads. Default: keep triggers in `description`. |
| `argument-hint` | The skill takes arguments | Square brackets: `[ticket-id]`, `[file] [format]`. Angle brackets in `description` render as `&lt;`/`&gt;`. |
| `arguments` | You want named positional args | Names map to positions, then use `$name` in the body instead of `$0`/`$1`. |
| `allowed-tools` | Tools the skill runs often should not prompt | **Pre-approval, not a restriction.** See "Per-turn semantics". Accepts space- or comma-separated strings, or a YAML list. |
| `disallowed-tools` | A tool must not be called while the skill is active | The real restriction. Example: `AskUserQuestion` for an unattended loop. |
| `model` | The skill needs a specific tier | Applies only when the user runs `/name`. If Claude invokes the skill itself, the session keeps its model. Use `inherit` to follow the session. |
| `effort` | The skill needs more (or less) reasoning than the session default | `low`, `medium`, `high`, `xhigh`, `max`. Replaces putting "ultrathink" in every skill. |
| `disable-model-invocation` | The skill has side effects (deploy, commit, send) | Only the user can trigger it. It also drops out of the listing, can't be preloaded into subagents, and **won't run from a session-scoped scheduled task**. |
| `user-invocable` | Background knowledge that shouldn't appear in `/` | `false` hides it from the menu, but Claude can still load it. |
| `context: fork` | Self-contained task with explicit instructions | Runs as a subagent with **no conversation history**. Forks run in the background by default, with the narrower background tool set. Never combine with `AskUserQuestion`. |
| `agent` | With `context: fork` | Subagent type for the fork. |
| `background` | With `context: fork` | `false` waits for the result in the invoking turn. |
| `paths` | The skill only matters for certain files | Globs relative to the working directory. It never activates for files outside it, such as a sibling worktree. |
| `hooks` | A rule must hold every time | Hooks are enforced. Skill text is only followed. |
| `shell` | Windows/PowerShell injection | Default `bash`. |
| `metadata`, `license`, `compatibility` | Packaging for the Agent Skills spec | Claude Code ignores them. |

## Per-turn semantics: what lapses after the user's next message

`allowed-tools`, `disallowed-tools`, `model`, and `effort` apply to **the turn that invokes the skill**. The skill's text stays in context, but these settings clear when the user sends their next message. Consequences:

- A review gate that ends the turn ("present X and wait for approval") drops the pre-approvals and the model override for the rest of the workflow. An `AskUserQuestion` answer arrives as a tool result rather than a new user message, so it most likely keeps them. That's an inference: the docs don't say so directly. Prefer `AskUserQuestion` gates either way.
- `allowed-tools` never limits what Claude can call. Listing fewer tools is not a safety boundary. Use `disallowed-tools`, permission deny rules, or hooks for that.
- Grant narrowly. `Bash(git log *)` is better than `Bash(git *)` is better than `Bash`. Put the `*` after the subcommand.
- Tool names: use `Agent`, not `Task`. It was renamed in v2.1.63; `Task` still works as an alias. Leave `TodoWrite` and the `TaskCreate` family out. They're off by default on current models.
- MCP tools in Claude Code are named `mcp__<server>__<tool>` (the platform docs' `ServerName:tool_name` is the API form). Deferred tools such as `CronCreate` still have to be loaded through `ToolSearch` in the skill body.

## Writing the description

- **Third person.** The text is injected into the system prompt. Write "Builds X…", not "Build X…", "I can…", or "You can…".
- **Formula:** what it does + when to use it + trigger phrases users actually say. Put the key use case first, because the listing truncates at 1,536 chars and drops whole descriptions for rarely used skills when it overflows.
- **Lean pushy.** Claude tends to under-trigger skills, so name the adjacent situations too ("…even if the user doesn't say 'skill'"). Then check for over-triggering with near-miss queries (see `evals.md`).
- **At most 1,024 chars and no angle brackets** keeps the description portable and readable.
- Bad: "Helps with projects." Bad: "Implements the Project entity model." Good: "Creates Linear initiatives… Use when… Triggers on 'create an initiative', …"

## Portability outside Claude Code

claude.ai skill uploads (which Cowork, cloud sessions, and cloud scheduled tasks use for personal skills), the Skills API, and `package_skill.py` accept only `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools`. **Any other key is a hard error** (`Unexpected key(s) in SKILL.md frontmatter: argument-hint`), and that includes `model`, `effort`, `argument-hint`, and `when_to_use`. Body-level `!` injection also does nothing outside Claude Code. A skill committed to a repo's `.claude/skills/` and read by a cloud session doesn't go through the upload path, so it can use every field.

This repo's skills are Claude Code-only (installed into `~/.claude/skills/`), so the extra keys are fine. Ask about portability only if the user plans to upload the skill or run it from cloud scheduled tasks or Cowork.

## String substitutions

Claude Code expands these in the SKILL.md body, but not in reference files:

| Token | Expands to |
|---|---|
| `$ARGUMENTS`, `$0`, `$1`, `$name` | Arguments passed on invocation |
| `${CLAUDE_SKILL_DIR}` | The skill's own directory. Use it to reference bundled scripts and files so paths resolve from any working directory. It's also expanded inside `allowed-tools` Bash rules. |
| `${CLAUDE_PROJECT_DIR}` | The project root |
| `${CLAUDE_EFFORT}` | Current effort level |

Because expansion happens on load, don't write these tokens literally in a SKILL.md body when you only mean to *describe* them. They'll be replaced. Keep teaching examples in references or templates, as this file does.

Injected commands (a `!` immediately followed by a backtick-quoted command, at line start or after whitespace) run before Claude sees the skill. The rules:

- **One failing command aborts the whole invocation**, and Claude never sees the skill. Guard any command that can fail in some working directory: `git branch --show-current 2>/dev/null || true`. Exit code 1 from search and comparison commands (grep, diff) is tolerated; anything else is not.
- A command that isn't allowed by permission rules or `allowed-tools` aborts too, except in auto mode. Pre-approve each program the block runs.
- Commands run in the session's current directory, so a globally installed skill can't assume a repo layout. Avoid globs (zsh errors on no match) and prefer `${CLAUDE_SKILL_DIR}` or `${CLAUDE_PROJECT_DIR}`.
- Output isn't re-scanned, and each command has a 2-minute timeout.
