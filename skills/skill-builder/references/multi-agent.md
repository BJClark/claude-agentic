# Multi-Agent Design for Skills

When a skill should hand work to subagents, a parallel fan-out ("swarm"), an agent team, or a dynamic workflow, and which model each worker should run on. Checked against the Claude Code docs on [subagents](https://code.claude.com/docs/en/sub-agents), [agent teams](https://code.claude.com/docs/en/agent-teams), and [workflows](https://code.claude.com/docs/en/workflows), and the platform's [model-choice guide](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model).

## Contents

- The rule of thumb
- The orchestration ladder
- Where delegation pays, and where it hurts
- Writing the delegation step
- Model routing
- Guardrails for swarms
- Anti-patterns

## The rule of thumb

> If the pieces can't run without talking to each other, don't split them. If they need to argue with each other, use a team. If you only need the result, use a subagent.

Anthropic reports teams spending months on elaborate multi-agent designs that a better-prompted single agent matched. Default to one agent, and add workers only where a step is **parallel**, **independent**, or **noisy to read**.

## The orchestration ladder

Climb only as high as the task needs. Each rung costs more tokens and more coordination.

| Rung | Primitive | Who holds the plan | Scale | Use when |
|---|---|---|---|---|
| 0. Single agent | none | Claude, in the main conversation | n/a | Iterative work, shared context, quick targeted edits. The default. |
| 1. Side-quest subagent | `Agent` | Claude, turn by turn | 1 per step | One read-heavy step (search, logs, file dumps) would flood the main context and its output won't be reused |
| 2. Parallel fan-out | several `Agent` calls in **one message** | Claude, turn by turn | A few per turn | Independent slices of the same job: breadth-first research, per-directory audits, multi-lens review |
| 3. Agent team | teammates + shared task list | The lead agent | 3–5 peers to start | Workers must share findings, challenge each other, or coordinate on their own |
| 4. Dynamic workflow | `Workflow` script | The script | Dozens to hundreds of agents | The orchestration is repeatable, too big for one context, needs resume, or wants scripted adversarial verification |

Notes per rung:
- **Rung 1–2** results return to the caller and are summarized, which is the cheapest way to parallelize. Subagents that Claude names when spawning them can also message each other.
- **Rung 3**: agent teams are **experimental and off by default** (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). A skill that needs a team must check for this and fall back to rung 2 when it's off. Token cost grows linearly with teammates. Start with 3–5, even for 15 tasks.
- **Rung 4**: a workflow needs **explicit opt-in**. A user invoking a skill whose instructions say to run a workflow counts. Saved workflows live in `.claude/workflows/` (project) or `~/.claude/workflows/` (personal) and run as `/name`. Runs over 25 agents or 1.5M projected tokens show a `Large workflow` warning. Pilot on a small slice first.

## Where delegation pays, and where it hurts

**Pays:**
- **Read-heavy side quests**: codebase search, log triage, dependency or prior-art sweeps. Keep the conclusion and throw away the dumps.
- **Breadth-first research**: several angles at once cover more ground than one agent can.
- **Repeatable specialist roles**: a read-only reviewer or a test runner. Delegation also locks a worker to a tool set or a cheaper model.
- **Team-shaped work** (rung 3):
  - multi-lens review, such as security, performance, and tests on one PR
  - debugging with competing hypotheses, where teammates try to disprove each other, which beats a single investigator's anchoring
  - new modules where each teammate owns separate files
  - cross-layer changes across frontend, backend, and tests
- **Independent verification**: a fresh agent checking another's work, instead of the worker grading itself. This matters most in loops (see `loop-design.md`).

**Hurts:**
- Iterative refinement, and plan → implement → test chains that lean on shared context.
- Sequential steps, same-file edits, and heavily interdependent tasks. The teams docs say a single session does better here.
- Quick targeted edits. Spawning one costs more than the edit.
- Steps that need `AskUserQuestion`. Subagents can't ask the user, so keep decision points in the main conversation.

## Writing the delegation step

A fresh subagent knows **nothing** about the conversation, so the skill's delegation prompt is the worker's entire world. For every delegated step, the skill should specify:

1. **Goal and scope**: what to find or do, and what is out of bounds (files, directories, a frozen scope).
2. **Context to carry**: the facts already established, what's been ruled out, and file paths to read. Don't make the worker rediscover them.
3. **Return shape**: paths and line numbers, a findings table, or a fixed schema, with a length cap. That's all that enters the caller's context.
4. **Agent type and model**: a named repo agent (`scout`, `researcher`, `developer`, `qa-engineer`, `architect`) or a general one, plus the model (see "Model routing").
5. **Merge and verify**: how the caller combines parallel results, dedupes them, and checks the important claims, by spot-reading a cited line or sending a second agent to try to refute it.

Instruct the skill to send independent `Agent` calls **in a single message** so they run concurrently. Calls spread across separate messages run one after another.

## Model routing

**Effort before tier.** The platform guidance is that tuning effort often beats switching models. Before bumping a step to a bigger model, try raising `effort` on the skill or the worker.

| Model alias | Route here | In skills |
|---|---|---|
| `haiku` | Subagent tasks, high-volume or cost-sensitive work | `scout`-style location, log triage, exploration, per-file mechanical checks, fan-out workers |
| `sonnet` | Everyday code generation, analysis, agentic tool use | Most skill orchestrators, implementation and review workers, `researcher` |
| `opus` | Multihour autonomous coding, large refactors, complex systems work | Open-ended design and critique, orchestrators of unattended loops that write |
| `fable` | Hours-long sessions, multistep deep research, analysis carried through to a finished deliverable | Rare in skills. Use only when evals at `xhigh`/`max` effort on Opus still fall short. It may bill to usage credits. |

Two documented mixing patterns:
- **Frontier orchestrator, cheap workers**: an `opus` or `sonnet` skill fans bulk work out to `haiku` workers and keeps the judgment calls itself. This is the default shape for swarm skills.
- **Cheap executor, frontier advisor**: a `sonnet`/`haiku` worker escalates hard decisions to a stronger reviewer (an `opus` subagent, or the advisor tool where it exists) instead of running everything on the big model.

How the model gets set:
- The Agent call's per-invocation `model` parameter (an alias only) beats the agent definition's `model`, which beats `CLAUDE_CODE_SUBAGENT_MODEL`, which beats the parent's model.
- In the skill text, write "spawn `scout` with model `haiku`" when the step's tier matters. Otherwise let the agent definition decide.
- Prefer aliases (`haiku`, `sonnet`) over pinned IDs in agent definitions. Pinned IDs go stale silently.
- The skill's own `model` field applies only when the user types `/name` (see `frontmatter.md`).

## Guardrails for swarms

- **Pilot first.** Run the fan-out on one slice (one directory, one question) and check the output and token use before running it over everything.
- **Cap the fan-out.** State a number, for example "up to 5 parallel workers", and a stop rule. "Spawn as many as needed" is unbounded spend.
- **Frozen scope per worker.** Give each worker its own file set or question. Overlapping writes between parallel workers corrupt each other. If workers must edit, give each a worktree (`isolation: worktree`) or a disjoint file set.
- **No silent expansion.** Workers report out-of-scope findings rather than acting on them.
- **Measure the swarm.** In Phase 4, compare the multi-agent version against a single-agent baseline on pass rate *and* tokens (see `evals.md`). If the swarm doesn't win on quality, it's over-built.

## Anti-patterns

- Splitting a sequential or same-file task across agents
- Delegating with a one-line prompt that assumes the worker saw the conversation
- Parallel `Agent` calls sent in separate messages, so they run serially
- Running every worker on the orchestrator's frontier model when the work is mechanical
- Bumping the model tier before trying effort
- An agent team with no fallback for when the experimental flag is off
- A workflow or large fan-out the user never opted into
- Letting the same agent that did the work verify it
