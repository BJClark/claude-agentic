# Frontmatter Reference (Agent Skills Open Standard)

Field semantics for `SKILL.md` frontmatter aligned with the [Agent Skills open standard (`agentskills.io`)](https://agentskills.io) so every skill works portably across Claude Code, Cursor, Antigravity, Codex, OpenCode, and Zed.

## Contents

- Standard portable fields
- Metadata conventions in this repo
- Writing the description
- Body portability guidelines

## Standard portable fields

Keep frontmatter restricted to these portable keys:

| Field | Required | Notes |
|---|---|---|
| `name` | Yes | Lowercase kebab-case, ≤64 chars, must match parent folder name. Avoid reserved words (`claude`, `anthropic`). |
| `description` | Yes | Third-person action summary + trigger guidance + negative boundaries. ≤1,024 chars (target 250–650), no `<` or `>`. |
| `license` | No | License identifier (e.g., `MIT`). |
| `compatibility` | No | ≤500 chars stating external CLIs, MCP servers, or runtime prerequisites. |
| `metadata` | No | Flat string-to-string map for repo-specific annotations. |

*(Avoid runtime-specific keys such as `model`, `effort`, `argument-hint`, `allowed-tools`, `disallowed-tools`, `context`, `background`, `user-invocable`, `disable-model-invocation`, or `hooks`—some upload paths and cross-agent loaders reject them.)*

## Metadata conventions in this repo

Use `metadata:` for portable hints that hosts or humans can read without breaking strict loaders:

```yaml
metadata:
  category: planning          # planning | research | implementation | review | ddd | pm | linear | git | meta | specialized
  arguments: "[ticket-id]"    # human-readable input hint
  invocation: manual          # optional: side-effectful skills only run when explicitly requested
  execution: isolated         # optional: non-interactive skills best run in isolated context
  recommended-tier: high      # optional: hint for high-reasoning model tiers
```

All `metadata` values must be plain strings.

## Writing the description

- **Third person, active verb.** Write `"Creates..."`, `"Audits..."`, `"Researches..."`—not `"Create..."` or `"I help with..."`.
- **Formula:** `[What it does]. Use when [specific user intents & natural phrasing]. Do not use for [adjacent skills / negative boundaries].`
- **Lean specific and realistic.** Include phrases users naturally type, without stuffing boilerplate.
- **Name adjacent skills explicitly** in `"Do not use for ..."` to prevent trigger collisions across overlapping workflows (e.g., `tech-spec` vs `create-plan` vs `iterate-plan` vs `ddd-plan`).
- **Manual-only skills:** also include `"Only run when explicitly requested by the user."` in `description`.

## Body portability guidelines

- Replace shell-injection blocks (`` !`...` ``) with plain instructions to inspect git or workspace state when applicable.
- Replace runtime substitution tokens (`${CLAUDE_SKILL_DIR}`, `$ARGUMENTS`) with relative Markdown links (`references/...`, `templates/...`, `scripts/...`) and natural language (`"the provided input"`).
- Describe interactions in host-neutral prose (`"ask the user to choose from concrete options"`, `"delegate to parallel subagents if supported, or run sequentially"`).
- Preserve all 7 `software-factory` anchor headings on the 6 factory stage skills and `create-plan/templates/plan-template.md` (`lint_skills.py` verifies them automatically).
