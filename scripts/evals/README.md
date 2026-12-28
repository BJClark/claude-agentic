# Skill Evaluation Suite

Three stdlib-only evaluation layers live here so `skills/*/` stays clean for `scripts/install.sh` (which runs `rsync --delete` on each skill directory).

## 1. Spec, Readability & Factory-Anchor Lint

Validates every `skills/*/SKILL.md` against the [Agent Skills open standard](https://agentskills.io) (`name`, `description`, `license`, `compatibility`, `metadata` by default; optional `--profile hybrid` or `--profile standard`), checks for host-proprietary body syntax, broken relative links, missing reference TOCs (>100 lines), readability metrics, description collision pairs, and verifies all 7 `software-factory` anchor headings remain intact.

```bash
python3 scripts/evals/lint_skills.py
python3 scripts/evals/lint_skills.py --profile hybrid --skills-dir path/to/snapshot --json-out report.json
```

## 2. Trigger Evals

Tests routing accuracy across all 37 skills using `evals/triggers.json` (positive queries, cross-skill near-misses, and negative/no-skill queries including manual-only boundaries).

```bash
# Deterministic offline BM25 + negative-trigger router (with optional CI regression gates)
python3 scripts/evals/run_trigger_evals.py --mode offline --show-misses
python3 scripts/evals/run_trigger_evals.py --mode offline --min-top1 0.85 --min-macro-f1 0.88

# Live LLM routing (outside sandbox; supports --category and --workers)
python3 scripts/evals/run_trigger_evals.py --mode claude --model sonnet --category near-miss,negative --workers 4 --show-misses
python3 scripts/evals/run_trigger_evals.py --mode openai --model gpt-4o-mini

# Export skill-creator compatible trigger set for one skill
python3 scripts/evals/run_trigger_evals.py --export-skill-creator create-plan
```

## 3. Output / Behavioral Evals

Validates 3+ checkable scenarios per skill (including at least one `boundary-stop` scenario) in `evals/output_evals.json`, copies `evals/fixtures/acme-billing/` into isolated scratch git repos per run, and grades assertions automatically into `grading.json`, `benchmark.json`, and `summary.md`.

```bash
python3 scripts/evals/run_output_evals.py --validate
python3 scripts/evals/run_output_evals.py --run --skill ubiquitous-language --dry-run
python3 scripts/evals/run_output_evals.py --run --skill write-artifact --model sonnet --judge-model sonnet
python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan \
  --out ~/.cache/skill-evals/create-plan-workspace/evals.json
```

## 4. CI Workflow (`.github/workflows/evals.yml`)

GitHub Actions runs all six stdlib-only checks on every pull request and push to `main`: `lint_skills.py`, offline trigger regression gates (`--min-top1 0.85 --min-macro-f1 0.88`), `run_output_evals.py --validate`, `acme-billing` unit tests, Gate 1 `ontology-check`, and `test-ontology-check`.

## 5. Fixture Repository (`evals/fixtures/acme-billing/`)

A self-contained Python stdlib fixture repo (code, passing `unittest` suite, Gherkin `.feature`, Gate-1-valid glossary + accepted/rejected decisions, DDD `01–06`, `.jeff/STORY_MAP.md`, ticket, research doc, tech spec, draft & approved plans) attached to scenarios in `evals/output_evals.json`.

```bash
python3 -m unittest discover -s evals/fixtures/acme-billing/tests
plugins/domain-design/skills/ubiquitous-language/scripts/ontology-check \
  evals/fixtures/acme-billing/research/glossary \
  evals/fixtures/acme-billing/research/decisions
```

Always keep live eval workspaces under `~/.cache/skill-evals/<skill>-workspace/`, never inside `skills/`.
