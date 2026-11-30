---
name: skill-builder
description: "Builds or improves Claude Code skills through a Research → Plan → Implement → Evaluate workflow with interactive review gates: trigger-ready descriptions, correct frontmatter, progressive disclosure, baseline-backed evals, multi-agent orchestration (subagent fan-out, agent teams, workflows, per-worker model routing), and loop-aware design for skills that run repeatedly via /goal, /loop, or CronCreate. Use when creating a new skill or slash command, refactoring or auditing an existing one, fixing a skill that under- or over-triggers, making a skill use parallel agents, or making it run on a loop, even if the user doesn't say 'skill'. Triggers on 'build a skill', 'create /foo skill', 'new skill for X', 'improve my X skill', 'why isn't my skill triggering', 'make this skill use a swarm', 'make this skill run on a loop'."
model: opus
effort: high
allowed-tools: Read, Grep, Glob, Write, Edit, Agent, Skill, AskUserQuestion, Bash(git *), Bash(ls *), Bash(wc *)
argument-hint: [skill-name | path/to/existing/SKILL.md]
---

# Skill Builder

A skill is instructions Claude follows on every future invocation, so its quality compounds. Aim for four things: it triggers when it should, loads only what it needs, asks the user at real decision points, and leaves an artifact behind.

**Sources of truth, in order.** Where these disagree, the higher one wins:
1. The current Claude Code docs, distilled in `${CLAUDE_SKILL_DIR}/references/frontmatter.md`. Re-check against https://code.claude.com/docs/en/skills when unsure.
2. This file plus `${CLAUDE_SKILL_DIR}/references/conventions.md` (repo conventions) and `${CLAUDE_SKILL_DIR}/references/evals.md` (how to measure).
3. `${CLAUDE_SKILL_DIR}/references/The-Complete-Guide-to-Building-Skill-for-Claude-3.pdf`. Still good on use-case categories, workflow patterns, and problem-first vs tool-first framing. Out of date on length limits, tool permissions, and testing.
4. Sibling skills in this repo. Many predate current docs and still carry unguarded `!` injection, "Ultrathink" headers, and `Task`/`TodoWrite` in `allowed-tools`. Borrow their structure, not those habits.

If the skill will run repeatedly (`/goal`, `/loop`, `/schedule`, `CronCreate`), also read `${CLAUDE_SKILL_DIR}/references/loop-design.md` before designing the workflow. If any of its steps delegate to subagents, fan out in parallel, or use an agent team or workflow, read `${CLAUDE_SKILL_DIR}/references/multi-agent.md`.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Last Commit**: !`git log -1 --oneline 2>/dev/null || true`
- **Skill folders here**: !`ls skills .claude/skills 2>/dev/null || true`

## Initial Response

1. **Pick the target location** from the context above:
   - The working directory is this `claude-agentic` repo (it has `skills/` and `scripts/install.sh`): write to `skills/[name]/`. Skills here load only after they're installed into `~/.claude/skills/`.
   - Anywhere else: ask with AskUserQuestion. Options: **project** (`.claude/skills/[name]/`, committed with the repo), **personal** (`~/.claude/skills/[name]/`, all your projects on this machine), **claude-agentic repo** (to share it later).
2. **If the argument names an existing skill** (a path, or a name that matches a folder): this is **improve mode**. Read the whole skill (SKILL.md, references, templates). Find what's wrong with it: under- or over-triggering, abandoned steps, stale frontmatter, more than 500 lines, unguarded injection. Then run Phase 1 with those findings as the use cases. Phase 4's baseline is the current version rather than no skill.
3. **If the argument is a new name**: begin Phase 1.
4. **If no argument**:
```
I'll help you build or improve a skill.

Please provide:
1. A skill name (kebab-case, e.g. `deploy-preview`) or a path to an existing SKILL.md
2. What it should do, or what's wrong with the current version

Tip: re-invoke as `/skill-builder my-skill-name` so the skill's tool pre-approvals and model apply to the whole run
```
Then wait for input. If the user replies with a name instead of re-invoking, continue anyway and expect a few more permission prompts.

Use AskUserQuestion for every gate in this workflow. The pre-approved tools, model, and effort clear when the user sends their next message (see `frontmatter.md`, "Per-turn semantics"). A plain-text "wait for approval" therefore drops them. An AskUserQuestion answer comes back as a tool result, so it most likely doesn't.

## Phase 1: Research & Requirements

Goal: know what the skill must do, what Claude already gets wrong without it, and how it fits the repo.

### 1a. Frame the skill

Determine the **framing**: is it *problem-first* (the user names an outcome and the skill picks the tools) or *tool-first* (a tool or MCP server is connected and the skill teaches how to use it well)?

Then ask in **one** AskUserQuestion call with four questions:
- **Category**: Document & Asset Creation (consistent output from templates and checklists) / Workflow Automation (multi-step with gates) / MCP Enhancement (workflow guidance over MCP tools) / Research & Analysis (investigate and document)
- **Scope**: Simple (one workflow, ~50 lines) / Medium (branching, templates, ~100–150 lines) / Complex (subagents, multi-phase, ~200–300 lines, references for the rest)
- **Cadence**: One-shot (the default) / Turn-based iterative (refines within a session until done or capped) / Goal-driven via `/goal` (stops on a verifiable condition) / Recurring-unattended via `/loop`, `/schedule`, or `CronCreate` (fires with no human between fires, e.g. `babysit-pr`)

- **Orchestration**: Single agent (the default) / Side-quest subagents (offload read-heavy steps) / Parallel fan-out (independent slices at once: research, audits, multi-lens review) / Agent team or workflow (workers must debate each other, or the run spans dozens of agents)

Recommend an Orchestration option instead of leaving it open. Lean toward fan-out when the skill's core work is breadth-first research, independent per-item review, or competing hypotheses. Lean toward single agent when the steps are sequential, edit the same files, or iterate on shared context. Read `multi-agent.md` for anything but Single agent.

Default to One-shot unless the work spans time or needs repeated unattended observation. Adding loop machinery nobody asked for is scope creep. For any other cadence, read `loop-design.md` now. Its requirements feed 1c, 2a, and 3d.

### 1b. Research conventions

Spawn a **researcher** agent (code-investigation mode) with model `haiku`, since this is a read-heavy sweep whose file dumps shouldn't land in the main context: "Find skills in `skills/` similar to [name] and [category]. Report their structure: phases, gates, templates, references, output paths, and which existing skills a new [name] would overlap or hand off to. Note frontmatter patterns, but flag any that use unguarded `!` injection, Ultrathink headers, or Task/TodoWrite as stale." Overlaps become near-miss trigger queries in 1c.

### 1c. Requirements and baseline

Work through these with the user:

1. **Use cases**: 2–3 concrete ones, with the phrases a user would actually type.
2. **Baseline gaps**: what goes wrong without the skill? Run 1–2 of the use-case prompts in an `Agent` subagent that doesn't have the skill, or collect failures the user has already seen. See `evals.md`, "Baseline first". Every instruction you write later should trace back to a gap here.
3. **Workflow**: the 3–7 major steps, and the pattern they follow: sequential orchestration, multi-MCP coordination, iterative refinement, context-aware tool selection, or domain-specific intelligence.
4. **Degrees of freedom**: which steps are fragile (exact commands, fixed formats, destructive operations) and need precise steps, and which need judgment and want heuristics plus the reason behind them.
5. **Tools**: what it calls, and which of those calls should skip the permission prompt.
6. **Output**: the artifact and its path.
7. **Decision points**: where the user must choose.
8. **Evals**: at least three output scenarios built from the baseline gaps, plus trigger queries (should-trigger and near-miss) unless the skill is user-invoked only. See `evals.md`.
9. **Orchestration map** (only if Orchestration isn't Single agent; see `multi-agent.md`):
   - which steps delegate, and why each is parallel, independent, or noisy to read
   - per worker: agent type, model, brief contents, and return shape
   - the fan-out cap
   - how results merge and get verified
   - for agent teams, the fallback when the experimental flag is off
10. **Loop behavior** (only if Cadence isn't One-shot): stop condition, state artifact path, fresh-vs-re-entry detection, auto-run whitelist and forbidden operations, interval. See `loop-design.md`.

Confirm with AskUserQuestion. Options: **Proceed to planning** / **Adjust requirements** / **Start over**.

### 1d. Write the research artifact

Create `research/YYYY-MM-DD-skill-builder-[name].md` (in another project, use its research folder, or ask):

```markdown
# Skill Research: [name]

## Use Cases
1. [Primary, with example trigger phrases]
2. [Secondary]
3. [Edge case or anti-pattern to avoid]

## Category / Framing / Cadence / Orchestration
[category] · [problem-first | tool-first] · [one-shot | turn-based | goal-driven | recurring] · [single | side-quests | fan-out | team/workflow]

## Orchestration Map (omit if single agent)
| Step | Primitive | Agent type | Model | Returns | Cap |
|---|---|---|---|---|---|
- **Merge & verify**: · **Team fallback**:

## Baseline (without the skill)
- [Observed gap 1, and how it was observed]
- [Observed gap 2]

## Requirements
- **Trigger**: · **Input**: · **Output**: [path + format] · **Tools**: · **Decision points**:
- **Fragile steps** (precise instructions): · **Judgment steps** (heuristics):

## Evals
- Output scenarios: [3+, one line each, with assertions]
- Trigger queries: [count should / should-not, or "user-invoked only, skipped"]

## Loop Design (omit entirely if one-shot)
- **Stop condition**: · **State artifact**: · **Re-entry detection**:
- **Auto-run whitelist**: · **Forbidden operations**: · **Interval**:

## Similar Skills
- [skill]: [pattern to borrow] / [what to differentiate from]
```

Gate with AskUserQuestion: **Research approved** / **Revise research** / **Stop here**.

## Phase 2: Plan & Design

Goal: design the full skill before writing it.

### 2a. Frontmatter

Draft it with `frontmatter.md` open. The rules that matter most:

- **description**: third person ("Creates…", not "Create…"). What it does, then when to use it, then trigger phrases. Key use case first. At most 1,024 characters, no angle brackets. Lean slightly pushy, since skills under-trigger more than they over-trigger. Keep trigger phrases here rather than in `when_to_use`.
- **model**: `sonnet` for most workflow and orchestration skills. `opus` for open-ended judgment (architecture, interface design, multi-agent coordination), and for loops that write with no per-cycle human review (see `loop-design.md`). It applies only when the user types `/name`. Delegated workers get their own tier, usually `haiku` for search, triage, and mechanical fan-out (see `multi-agent.md`, "Model routing").
- **effort**: leave it unset unless the skill needs deep reasoning throughout, then use `high`. Try raising effort before bumping the model tier, because effort is often the better and cheaper lever. Don't add "ultrathink" headers by default.
- **allowed-tools**: this pre-approves tools for the invoking turn and restricts nothing. List the commands the skill runs often, narrowed (`Bash(gh pr view *)`, not `Bash`). Include every program the Current Context block runs, or the skill aborts on load. Use `Agent`, not `Task`, and leave out `TodoWrite`.
- **disallowed-tools**: use it when something must not happen, e.g. `AskUserQuestion` in an unattended loop.
- **disable-model-invocation: true**: for skills with side effects the user should time (deploy, commit, send). It also stops session-scoped scheduled tasks from firing the skill.
- **context: fork**: never with `AskUserQuestion`. A fork has no conversation history and runs in the background by default.
- **argument-hint**: square brackets. Recurring loops add a re-entry marker: `[id] [cycle?]`.

### 2b. Instruction flow

Outline:

1. **Header**: a title and one paragraph on purpose. Put the rules that must survive compaction near the top. After compaction only the first ~5,000 tokens of a skill are re-attached.
2. **Input**: the arguments placeholder (see the template).
3. **Current Context**: optional. Every command is guarded with `2>/dev/null || true`, makes no assumption about the working directory, and is pre-approved.
4. **Initial Response**: behavior with and without arguments. Loop skills also detect fresh start vs re-entry here (see `babysit-pr`).
5. **Process steps**: for each, the tools, the AskUserQuestion decisions, the artifacts, and the failure handling.
6. **Guidelines**: standing rules that apply across the whole task ("run tests after every edit", not "run the tests"). Claude doesn't re-read the file on later turns.

Writing rules:
- Match prescriptiveness to fragility. Give exact commands for fragile steps and heuristics plus the reason for judgment steps.
- Explain why instead of shouting ALWAYS or NEVER. Save absolutes for real hard limits.
- No dated instructions ("as of March…", "the new API"). They go stale silently.
- Reference bundled files through the skill-dir substitution token so paths resolve from any directory. The exact token is in `frontmatter.md`, "String substitutions". Don't paste a resolved absolute path.
- Name MCP tools in full, as `mcp__[server]__[tool]`.
- Delegation steps carry everything a worker with no history needs: the goal, the scope, the facts already established, the return shape, the agent type, and the model. Tell the skill to send independent `Agent` calls in one message so they run in parallel. Keep `AskUserQuestion` decisions in the main conversation, because subagents can't ask the user.

### 2c. Templates and 2d. References (if needed)

- Templates: `[skill-dir]/templates/[name].md`, for structured artifacts the skill writes. This repo uses `templates/`; the open spec calls the folder `assets/`. Either works.
- References: `[skill-dir]/references/[topic].md`, for detail that would push SKILL.md past 500 lines. Link them directly from SKILL.md, one level deep, never reference → reference. Any reference over 100 lines starts with a table of contents.

### 2e. Present the plan

Show the directory tree, the frontmatter, the instruction flow, the decision points, the artifacts, and the eval plan. Gate with AskUserQuestion: **Implement it** / **Change the plan** / **Back to research**.

## Phase 3: Implement

**Improve mode only, before editing anything:** snapshot the current skill with `cp -R [skill-dir] ~/.cache/skill-evals/[name]-workspace/skill-snapshot/`. Phase 4 compares against this snapshot. Without it there is no baseline left to compare against.

### 3a. Write SKILL.md

Start from `${CLAUDE_SKILL_DIR}/templates/skill-template.md`, then shape it to the plan.

- Instructions are specific and actionable. "Run `python scripts/validate.py --input [file]`" beats "validate the data".
- AskUserQuestion handles every user decision, with options built from what was actually found, never a generic yes/no.
- Include one realistic example of input and expected output, and a short troubleshooting section for the failures the baseline exposed.
- Use the same terms throughout. Don't use XML or HTML tags.

### 3b. Templates and 3c. References

Write them as planned.

### 3d. Mechanical checklist

Check only what's easy to get wrong. Don't narrate a full re-review.

- [ ] Folder name is kebab-case and matches `name`
- [ ] `description` is in the third person, says what, when, and triggers, is at most 1,024 chars, and has no angle brackets
- [ ] SKILL.md is under 500 lines (`wc -l`)
- [ ] Every Current Context command is guarded (`|| true`) and its program is in `allowed-tools`
- [ ] `allowed-tools` is narrow and uses current names (`Agent`, no `TodoWrite`)
- [ ] No `context: fork` alongside `AskUserQuestion`
- [ ] Reference links are one level deep and resolve. References over 100 lines have a table of contents
- [ ] No dated instructions, and no literal substitution tokens used as prose in the body

If Orchestration isn't Single agent, also check (see `multi-agent.md`):
- [ ] Every delegated step is parallel, independent, or noisy to read. Nothing sequential or same-file is split
- [ ] Each delegation brief is self-contained and names the agent type, the model, and the return shape
- [ ] Parallel calls are sent in one message, with a stated fan-out cap and a merge-and-verify step
- [ ] Workers run on the cheapest tier that fits. Agent teams have a fallback, and workflows have the user's opt-in

If Cadence isn't One-shot, also check (see `loop-design.md`):
- [ ] The stop condition can be checked mechanically, and the user has a way to stop the loop
- [ ] The state artifact path is defined, and Initial Response detects re-entry
- [ ] The auto-run whitelist and the forbidden operations are both written out
- [ ] Cron intervals are off-minute and have a back-off trigger
- [ ] An unattended loop that writes uses `opus`, sets `disallowed-tools: AskUserQuestion`, and is fired as the literal `/name` prompt

## Phase 4: Evaluate & Ship

Goal: show that the skill beats the baseline before calling it done. Follow `${CLAUDE_SKILL_DIR}/references/evals.md`, and scale the depth to the Scope picked in 1a (it has a table).

1. Ask with AskUserQuestion: **Run evals with skill-creator** (preferred for Medium and Complex) / **Quick inline evals** (Simple) / **Skip evals** (record the reason in the research artifact).
2. For skill-creator: invoke it with the `Skill` tool, passing the skill path, the scenarios, and the trigger queries from 1c. Point its workspace at `~/.cache/skill-evals/[name]-workspace/` so nothing lands in `skills/`.
3. Report the with-skill vs baseline pass rates, the trigger hit rate, and the token and time overhead. Fix what failed, then re-run the failing cases.
4. Show the created files, their line counts, the invocation syntax, and how to install it:
   - This repo: copy only this skill (`rsync -a skills/[name]/ ~/.claude/skills/[name]/`), or run `scripts/install.sh`. Warn that `install.sh` runs `rsync --delete` over all of `~/.claude/skills`, `commands`, and `agents`.
   - Project or personal targets: already live. Claude Code picks up changes mid-session.

Final gate with AskUserQuestion: **Ship it** / **Tweak** (name what to change) / **Major rework** (back to Phase 2). After a tweak, re-run the eval cases it affects.

## Guidelines

1. **Measure before you write.** Instructions that don't close an observed gap are noise. Build the evals before the bulk of the content.
2. **The description decides triggering.** Write it in the third person with real trigger phrases, and test it against near-misses as well as hits.
3. **Progressive disclosure.** The frontmatter is always loaded, the SKILL.md body (under 500 lines) loads on use, and references load on demand, one level deep.
4. **Pre-approve narrowly, restrict explicitly.** `allowed-tools` only removes prompts. `disallowed-tools`, deny rules, and hooks are what restrict.
5. **Fragility sets prescriptiveness.** Exact steps where mistakes are costly, explained heuristics where judgment helps.
6. **Interactive by default.** Ask with AskUserQuestion at real decision points, with options tailored to what was found. Don't ask about choices that have an obvious default.
7. **Artifact-driven.** Skills write concrete files at known paths, not just chat output.
8. **Convention over configuration, with current docs above conventions.** Copy sibling skills' structure, but not patterns that the docs have since replaced.
9. **Start on one hard case.** Get one challenging use case working end to end, then broaden.
10. **Loop machinery only when earned.** Default to one-shot. Apply `loop-design.md` only for loop cadences.
11. **Swarm where it pays.** Encourage parallel agents for breadth-first research, independent per-item work, multi-lens review, and competing hypotheses. Use a subagent when only the result matters, and a team when workers must argue. Keep sequential, iterative, and same-file work in one agent. Route each worker to the cheapest model that fits, and try effort before a bigger tier.
