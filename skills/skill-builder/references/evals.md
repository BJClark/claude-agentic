# Evaluating a Skill

How to prove a skill helps before shipping it. This follows the platform's evaluation-driven development and the `skill-creator` eval loop. Size the effort to the skill's scope (see "How much to run").

## Contents

- Baseline first
- Output evals
- Trigger evals
- Running them
- How much to run

## Baseline first

Before writing instructions, see what Claude does **without** the skill:

1. Pick 1–3 representative prompts from the use cases in Phase 1c.
2. Run them without the skill. Use an `Agent` subagent given only the prompt, or reason from failures the user has already observed.
3. Record concrete gaps: wrong output path, a skipped step, a wrong tool, too many questions, a missed convention.

Write instructions that close those gaps and nothing else. Content that doesn't address an observed gap is a candidate for deletion.

## Output evals

Write at least **three** scenarios, each built from a baseline gap:

```json
{
  "skill": "deploy-preview",
  "query": "Spin up a preview for PR 412 and post the URL on the ticket",
  "files": [],
  "expected_behavior": [
    "Reads the PR's branch with gh before deploying",
    "Writes the preview URL to the Linear ticket, not just chat",
    "Asks before touching production config"
  ]
}
```

- Assertions must be checkable from the transcript or output files. "Good quality" is not checkable. "Writes `research/YYYY-MM-DD-*.md` with a Requirements section" is.
- Include one scenario that should make the skill **stop or ask** (missing input, out of scope).
- An assertion that passes with and without the skill doesn't discriminate. Replace it.

## Trigger evals

Skip these for skills with `disable-model-invocation: true` (only the user can trigger them).

Write about 20 realistic queries and save them as `[{"query": "...", "should_trigger": true|false}]`:

- **8–10 should-trigger** queries: different phrasings, casual and formal, including ones that never name the skill.
- **8–10 should-not-trigger near-misses** that share keywords but need something else, such as an adjacent skill in this repo. "Create a plan" is a near-miss for `/skill-builder` because it belongs to `/create-plan`.
- Make them concrete and specific, with file paths, ticket IDs, and context, the way a real user types.

## Running them

**Preferred:** hand off to the installed `skill-creator` skill through the `Skill` tool (`anthropic-skills:skill-creator`). Pass the skill path, the scenarios, and the trigger queries. It runs with-skill and baseline subagents, grades assertions into `grading.json`, aggregates `benchmark.json`, and can tune the description against the trigger set.

**Workspace location:** skill-creator defaults to a `[skill-name]-workspace/` folder **next to** the skill. Here that would be inside `skills/`, and `scripts/install.sh` would then sync it into `~/.claude/skills/`. Tell it to use `~/.cache/skill-evals/[skill-name]-workspace/` instead. Never use a path under `/tmp`.

**Fallback (no skill-creator):** for each scenario, spawn two `Agent` subagents, one told to follow the new SKILL.md and one given only the prompt. Grade each assertion as pass or fail with evidence, and report the pass-rate difference. For triggering, ask the user to try the top 3 should-trigger and top 3 near-miss queries in a fresh session.

**Multi-agent skills:** run a single-agent variant as an extra baseline and compare pass rate and tokens. A fan-out that costs 3× the tokens without beating the single agent on assertions is over-built, so collapse it. Also check that fan-out workers on `haiku` pass the assertions, and move a worker up a tier only where they fail.

**Models:** the platform checklist asks for tests on Haiku, Sonnet, and Opus. At minimum, test on the model in the skill's `model` field and on the cheapest model likely to run it. What works on Opus can under-specify for Haiku.

## How much to run

| Scope (Phase 1a) | Baseline | Output evals | Trigger evals | Models |
|---|---|---|---|---|
| Simple | Reasoned from observed failures | 3, graded inline | Top 3 + 3 near-misses | Target model |
| Medium | 1–2 real runs | 3+, via skill-creator | ~20 queries | Target + one cheaper model |
| Complex or loop | 2–3 real runs | 3+ per major branch | ~20 queries | Haiku, Sonnet, Opus |

The user can skip evals. When they do, record the skip and the reason in the research artifact, so the next iteration knows the skill is unmeasured.
