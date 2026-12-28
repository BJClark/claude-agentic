# Cross-Agent Skill Overhaul & Eval Report (2026-12-28)

All 37 skills in `skills/` were refactored to follow the [Agent Skills open standard (`agentskills.io`)](https://agentskills.io) and rewritten for human readability, alongside a new stdlib-only 3-layer eval suite in `evals/` and `scripts/evals/` (kept outside `skills/` so `scripts/install.sh` stays clean).

## 1. Spec, Portability & Readability Lint (`scripts/evals/lint_skills.py`)

| Metric | Before (Baseline) | Pass 1 | Pass 2 (Final SOP) | Total Change |
|---|---|---|---|---|
| Skills with errors | 37 / 37 | 0 / 37 | **0 / 37** | -37 |
| Total lint errors | 223 | 0 | **0** | -223 |
| Total warnings | 10 | 0 | **0** | -10 |
| Non-standard frontmatter skills | 37 / 37 | 0 / 37 | **0 / 37** | -37 |
| Claude-proprietary/stale body hits | 149 | 0 | **0** | -149 |
| Reference files >100 lines missing TOC | 9 | 0 | **0** | -9 |
| Broken relative links | 0 | 0 | **0** | 0 |
| `software-factory` anchor headings | 7 / 7 | 1 / 7 | **7 / 7** | 0 (preserved) |
| Total `SKILL.md` lines (avg) | 4,959 (134.0) | 3,129 (84.6) | **2,190 (59.2)** | **-55.8%** |
| Avg description length | 401.9 chars | 561.9 chars | **562.0 chars** | +160.1 chars |
| Avg sentence length | 19.5 words | 17.9 words | **15.7 words** | -3.8 words |
| Shouted caps (`ALWAYS`/`NEVER`/`MUST`/etc.) | 4 | 0 | **0** | -4 |

### Pass 2 additions (branch `skill-overhaul`)
- Standardized all 37 skills to the **SOP/Playbook layout**: 3-line ASCII flow diagram, **Quick vs Full** sizing on core skills (auto-skipping absent glossary/MADR/BDD/Linear), compact `## Rules & Inline Contracts` table folding the 20% most-violated `references/` rules inline (with priority on DDD ID continuity and ontology/Gate 1 contracts), and `Do / Gate / Artifact` steps.
- Restored **strict `agentskills.io` frontmatter** (`name`, `description`, `compatibility`, `metadata` only) so skills stay compatible with Claude Desktop/Cowork and cross-agent loaders.
- Preserved and lint-guarded all **7 `software-factory` anchor headings**:
  - `create-plan/templates/plan-template.md`: `## Overview`
  - `create-plan/SKILL.md`: `## Step 1: Resolve the input and load priors`
  - `tech-spec/SKILL.md`: `## Step 1: Resolve the input and load priors`
  - `research-codebase/SKILL.md`: `## Step 1: Pin the question`
  - `implement-plan/SKILL.md`: `## Approval gate`
  - `improve-issue/SKILL.md`: `## Process Steps`
  - `describe-pr/SKILL.md`: `## Steps`
- Built self-contained fixture repo at `evals/fixtures/acme-billing/` (passing `unittest` suite: 3/3 OK; Gate 1 `ontology-check`: 4 files well formed; Gherkin `.feature`, DDD `01–06`, `.jeff/STORY_MAP.md`, ticket, research doc, tech spec, draft & approved plans) and wired **41** output eval scenarios to real fixture paths verified by `run_output_evals.py --validate`.

### What changed across all 37 skills
- Standardized YAML frontmatter to portable `agentskills.io` keys (`name`, `description`, `compatibility`, `metadata`).
- Removed vendor-specific frontmatter keys (`model`, `effort`, `argument-hint`, `allowed-tools`, `context`, `background`, `user-invocable`, `disable-model-invocation`, `hooks`).
- Replaced all `` !`...` `` shell injections, `Ultrathink` directives, `${CLAUDE_SKILL_DIR}`, `$ARGUMENTS`, `AskUserQuestion`, `TodoWrite`, `ToolSearch`, `Task(`/`Agent(`, `Skill(skill: ...)`, stale HTML/TODO comments, and hardcoded personal workspace names (`Stellar`, `Kickplan`, `Meerkat`, `AURA`).
- Rewrote descriptions in third person with explicit `"Use when ..."` triggers and `"Do not use for ..."` negative boundaries (including manual-only notices for `commit` and `analyze-project`).
- Unpacked dense shorthand into crisp `## Core Rules`, `## Inputs`, numbered `## Workflow`, and `## Troubleshooting` sections.
- Updated `skills/skill-builder/` (`SKILL.md`, `references/frontmatter.md`, `references/conventions.md`, `references/evals.md`, `templates/skill-template.md`) to teach the portable standard.
- Added `## Contents` tables of contents to all 9 reference files over 100 lines that lacked one.

## 2. Trigger Routing Evals (`evals/triggers.json`, 201 queries)

Run with the unchanged deterministic offline BM25 + phrase + negative-trigger router (`threshold=1.6`):

| Metric | Before (Baseline) | After | Delta |
|---|---|---|---|
| Top-1 accuracy | 80.6% | **86.6%** | **+6.0 pp** |
| Top-3 recall | 91.5% | **95.0%** | **+3.5 pp** |
| Macro F1 | 83.5% | **89.7%** | **+6.2 pp** |
| Near-miss accuracy (45 queries) | 71.1% | **75.6%** | **+4.5 pp** |
| Negative accuracy (8 queries) | 0.0% | **12.5%** | **+12.5 pp** |

*Note on negative accuracy:* With a fixed lexical BM25 threshold of `1.6`, single incidental word overlaps (e.g. `"worst"`, `"local"`, `"format"`) still cross threshold in offline mode. Use live LLM routing (`--mode claude` or `--mode openai`) outside the sandbox for calibrated precision/recall on no-skill negatives.

## 3. Output / Behavioral Evals (`evals/output_evals.json`)

- **Coverage**: **37 / 37 skills**, **111 scenarios** (`37 core`, `37 edge`, `37 boundary-stop`), **244 checkable assertions**.
- **Validation**: `python3 scripts/evals/run_output_evals.py --validate` exits `0`.
- **Export verified**: `python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan` outputs valid `skill-creator` format.

## 4. Blind A/B Judge Evaluation (6 Stratified Skills)

A read-only subagent judged randomized A/B pairs for `create-plan`, `implement-plan`, `improve-issue`, `describe-pr`, `critique`, and `ddd-align` against `evals/output_evals.json` without access to the key or repo `skills/` folders.

Unblinded results (**AFTER won 6 / 6**):

| Skill | Readability (Before -> After) | Eval Completeness (Before -> After) | Portability (Before -> After) | Winner |
|---|---|---|---|---|
| `create-plan` | 3 -> **5** | 5 -> **5** | 1 -> **4** | **After** |
| `implement-plan` | 4 -> **5** | 5 -> **5** | 1 -> **5** | **After** |
| `improve-issue` | 3 -> **5** | 5 -> **5** | 1 -> **5** | **After** |
| `describe-pr` | 3 -> **5** | 5 -> **5** | 1 -> **5** | **After** |
| `critique` | 4 -> **5** | 5 -> **5** | 1 -> **5** | **After** |
| `ddd-align` | 3 -> **5** | 4 -> **5** | 1 -> **5** | **After** |
| **Total (out of 90)** | **20 -> 30** | **29 -> 30** | **6 -> 29** | **6 / 6 After** |

*(Note: `create-plan` scored 4/5 on portability because it intentionally references `decision-makers: [claude]` for unconfirmed records per the `write-artifact` / ontology contract.)*

### Minor regressions caught by the judge and restored after judging
- **`create-plan`**: restored `.jeff/decisions/` fallback for new records, explicit `source` / `affects` / `supersedes` args, `references/records.md` section anchors (`§1`, `§2`, `§4`), exact `## Phase N:` heading convention note, and the 2-call follow-up fan-out cap.
- **`implement-plan`**: tightened the orchestrator rule against direct source edits/verification when subagents are supported, restored consecutive-phase gate skipping wording, and clarified manual checkbox ticking after user confirmation.
- **`critique`**: restored concrete severity rubric examples (N+1, reach-through past aggregate root, missing FK/NOT NULL/unique, service-vs-concern, verb-shaped controller action, boolean-vs-record).

## 5. Running Live LLM Evals Outside the Sandbox

```bash
# Live trigger routing
python3 scripts/evals/run_trigger_evals.py --mode claude --model sonnet --show-misses
python3 scripts/evals/run_trigger_evals.py --mode openai --model gpt-4o-mini --show-misses

# Live output evals (with-skill vs baseline)
python3 scripts/evals/run_output_evals.py --run --skill create-plan --model sonnet

# Export a skill-creator workspace (kept outside skills/)
python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan \
  --out ~/.cache/skill-evals/create-plan-workspace/evals.json
```
