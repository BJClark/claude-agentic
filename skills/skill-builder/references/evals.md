# Evaluating a Skill

How to verify a skill is portable, triggers accurately, and outperforms a baseline before shipping it. Keep all eval datasets in `evals/`, runners in `scripts/evals/`, and temporary run workspaces in `~/.cache/skill-evals/<skill>-workspace/` (never inside `skills/`).

## Contents

- Baseline first
- Layer 1: Spec & readability lint
- Layer 2: Trigger evals
- Layer 3: Output evals
- How much to run

## Baseline first

Before writing or refactoring instructions, capture what goes wrong without the skill (or snapshot the existing version in improve mode):
1. Pick 1–3 representative prompts from the skill's use cases.
2. Record concrete failures: wrong output path, skipped step, premature edits, missed convention, vague questions, or cross-agent syntax errors.
3. Every instruction you add should close an observed gap.

## Layer 1: Spec & readability lint

Run the stdlib-only validator against all skills or a snapshot directory:

```bash
python3 scripts/evals/lint_skills.py
python3 scripts/evals/lint_skills.py --skills-dir path/to/snapshot --json-out report.json
```

Checks `agentskills.io` frontmatter keys, kebab-case `name` matching folder, third-person `description` with trigger guidance, `<500` line limit, absence of Claude-proprietary body syntax, valid relative links, reference TOCs (>100 lines), shouted caps, sentence length, and description collision pairs.

## Layer 2: Trigger evals

Shared dataset: `evals/triggers.json` (each entry has `id`, `query`, `expected_skill`, `category`, and `confusable_with`). Include:
- 4+ realistic positive queries per skill (phrased like real users, without naming the skill verbatim)
- Cross-skill near-miss queries separating overlapping skills
- Negative (`expected_skill: null`) queries, including casual phrasing that should not auto-trigger manual-only skills

Run offline or live:

```bash
# Deterministic offline BM25 + negative-trigger router (zero API cost)
python3 scripts/evals/run_trigger_evals.py --mode offline --show-misses

# Live LLM routing (outside sandbox with Claude CLI or OPENAI_API_KEY)
python3 scripts/evals/run_trigger_evals.py --mode claude --model sonnet
python3 scripts/evals/run_trigger_evals.py --mode openai --model gpt-4o-mini

# Export skill-creator format for a single skill
python3 scripts/evals/run_trigger_evals.py --export-skill-creator create-plan
```

## Layer 3: Output evals

Shared dataset: `evals/output_evals.json` (minimum 3 checkable scenarios per skill: `core`, `edge`, and `boundary-stop`). Assertions must be verifiable from transcripts or written files—avoid vague labels like `"good quality"`.

```bash
python3 scripts/evals/run_output_evals.py --validate
python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan \
  --out ~/.cache/skill-evals/create-plan-workspace/evals.json
python3 scripts/evals/run_output_evals.py --run --skill create-plan --model sonnet
```

## How much to run

| Scope | Baseline | Spec lint | Trigger evals | Output evals |
|---|---|---|---|---|
| Simple | Observed gaps | `lint_skills.py` | 4 positives + near-misses | 3 scenarios (1 `boundary-stop`) |
| Medium | 1–2 runs / snapshot | `lint_skills.py` | Offline + live spot check | 3+ via `skill-creator` or `--run` |
| Complex / loop | 2–3 runs / snapshot | `lint_skills.py` | Full offline + live LLM router | 3+ per branch + blind A/B review |
