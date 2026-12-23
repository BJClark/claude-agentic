# Factory-mode eval runner

Runs the cases in `skills/<skill>/evals/factory-mode.json` with `claude -p` against a scratch GitHub
repository and grades them. It spends subscription usage (or API credit): about $0.15 to $1.50 a run at
list price.

```sh
export FACTORY_EVAL_SANDBOX=<owner>/<scratch-repo>          # a small Node repo the run may push branches to
export FACTORY_EVAL_SETTINGS=<settings.json>                # passed with --settings on every run
export FACTORY_EVAL_SCHEMA=<path>/stage_result.json

python3 -I scripts/evals/run_factory_evals.py run --only improve-issue:well-specified   # smoke test
python3 -I scripts/evals/run_factory_evals.py --cap 60 run --mode all --parallel 3      # everything
python3 -I scripts/evals/run_factory_evals.py report                                    # write results/*.md
python3 -I scripts/evals/run_factory_evals.py cleanup                                   # close PRs, delete branches
```

The settings file needs `"disableAllHooks": true` if your user settings define hooks: the runner labels any
run with a hook event `harness-error`.

## What a run does

1. Clones the scratch repo into `~/.cache/skill-evals/<skill>-workspace/factory-mode/<session>/<scenario>/a<N>/repo`
   and checks out the ticket branch, with a unique suffix so parallel runs do not collide on the remote.
2. Installs the six skills under test as project skills named `factory-<name>` (the `model:` line and
   `evals/` removed), because a personal skill in `~/.claude/skills` wins over a project skill of the same
   name. The files are hidden from `git status`.
3. Realises the scenario's `setup` from `fixtures/` (the `SETUP` table in the script). A re-run scenario
   starts from a copy of its parent scenario's repo.
4. Runs `claude -p --output-format stream-json --verbose --permission-mode bypassPermissions --model <tier>
   --max-budget-usd 3 --strict-mcp-config` with no MCP servers, a scrubbed environment, and a `linear`
   stub first on `PATH` that records calls and fails. A `pre-push` hook rejects a push to any branch but
   the ticket branch.
5. Grades. Code checks the six shared `factory_assertions` and `expected_stage_result`. A Sonnet judge with
   no tools grades `expected_behavior`, `method_assertions` and the skill's fourth pass criterion from the
   transcript, the repo diff and the facts the code gathered.

Interactive baselines (`--mode interactive`) run the same skill text and the same ticket without the
`FACTORY_MODE=1` and `STAGE=` lines and without the untrusted-data block. `claude -p` cannot answer
`AskUserQuestion`, so the prompt tells the skill to write out each question and proceed on its recommended
default. Only `method_assertions` and the interactive scenario's `expected_behavior` are graded on them.

## Stops

The runner starts no new run once the ledger for the session plus the budgets of runs in flight would
pass `--cap`, and it kills the run and stops on a `rate_limit_event` whose status is `rejected` or an
`api_retry` event that carries `usage_limit`.

## Fixture

`fixtures/adaptations.json` maps the web-app tickets in the eval files to the text-helpers library.
`fixtures/files/` holds the earlier-stage artifacts a scenario needs (research docs, a tech spec, plans);
`fixtures/overlays.json` holds the edits that make up the implementation commits for the describe-pr scenarios.
