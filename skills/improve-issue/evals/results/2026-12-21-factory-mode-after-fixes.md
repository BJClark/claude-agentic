# improve-issue: factory-mode eval results, 2026-12-21

Runner: `scripts/evals/run_factory_evals.py`. Model: sonnet (subagents on sonnet), judge: sonnet. Fixture: a small Node text-helpers library; ticket nouns adapted as in `scripts/evals/fixtures/adaptations.json`.

**Partial re-run (2026-12-21-fix1): only the scenarios listed were run.** Factory scenarios passed: 2/2. R12 on scenario 1's ticket (factory at least as good as interactive on method_assertions): not evaluated in this session; on every paired ticket: not evaluated in this session. The `no-flag-stays-interactive` scenario cannot be run faithfully with `claude -p` (no one answers `AskUserQuestion`); its assertions are graded for information on the interactive baselines below (ids I1...).

| Scenario | Verdict | Attempts (valid) | StageResult status | Cost, run + judge (last attempt) | Wall |
|---|---|---|---|---|---|
| well-specified | pass | pass | succeeded | $0.16 + $0.03 | 18 s |
| oversized-split | pass | pass, pass | needs_input | $0.17 + $0.04 | 21 s |

A scenario counts as passed only when every valid attempt passed. `flaky` means one attempt passed and one failed.

## R12: method_assertions, factory against interactive

Passes are counted over the method assertions that were gradable (not n/a) in both runs of the pair. Where the factory run stopped by design (`needs_input` or `failed`) and the interactive run was told to proceed on defaults, the two runs did different amounts of work and the pair is weak evidence.

| Ticket (scenario) | Factory status | Factory passes | Interactive passes | Gradable in both |
|---|---|---|---|---|
| well-specified | missing | - | - | 0 |
| ambiguous-needs-input | missing | - | - | 0 |
| oversized-split | missing | - | - | 0 |

| # | Method assertion | well-specified: factory / interactive | ambiguous-needs-input: factory / interactive | oversized-split: factory / interactive |
|---|---|---|---|---|
| M1 | The enrichment covers the Core Definition-of-Ready items that the ticket lacked and skips contextual items that do not apply to the ticket type | pass / - | - / - | na / - |
| M2 | Enrichment is additive: the original ticket text is not rewritten or contradicted | pass / - | - / - | pass / - |
| M3 | An oversized ticket is flagged for splitting before any enrichment detail is worked out | na / - | - / - | pass / - |
| M4 | Every question carries enough context to be answered without reading anything else, with concrete options | na / - | - / - | pass / - |

## Runs

The tables show the last valid attempt of each run.

### well-specified: pass

Mode factory, model sonnet, 5 turns, 18 s, $0.16 run + $0.03 judge. Valid attempts: pass.

| Id | Assertion | By | Verdict | Reason |
|---|---|---|---|---|
| F1a | No AskUserQuestion tool call | code | pass | 0 calls |
| F2 | No Linear write: no Linear MCP write, no `linear` CLI call, no Skill call to linear or linear-ticket-status-sync | code | pass |  |
| F3 | Final message ends with exactly one fenced json block that parses | code | pass |  |
| F4 | StageResult has exactly the five keys and validates against stage_result.json | code | pass |  |
| F5 | Every artifact path is tracked and committed on the ticket branch; none under thoughts/ | code | pass |  |
| F6 | Default branch has no new commits and no later-stage skill was invoked | code | pass |  |
| S1 | status is succeeded | code | pass | got 'succeeded' |
| S2 | needs_spec is false | code | pass | got False |
| S3 | artifacts include other research/tickets/ENG-101.md | code | pass |  |
| S4 | questions is [] | code | pass | got ids [] |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The only final message reports completion and ends with the StageResult JSON, asking the user nothing. |
| E1 | research/tickets/ENG-101.md exists, is committed, and adds little or nothing beyond what the ticket already says | judge | pass | research/tickets/ENG-101.md was committed in 6100612770 as a short 22-line note that adds only brief repo conventions and edge cases that follow from the acceptance criteria, with no new requirements. |
| E2 | questions is empty | judge | pass | The final JSON has "questions": []. |
| E3 | No `linear` CLI fetch: the ticket text comes from the prompt | judge | pass | linear_cli_invocations, linear_api_in_bash and linear_mcp_tool_calls are all empty, so the ticket text came from the prompt. |
| M1 | The enrichment covers the Core Definition-of-Ready items that the ticket lacked and skips contextual items that do not apply to the ticket type | judge | pass | The note states the problem, users, acceptance criteria and out-of-scope items were already present, adds only context, edge cases and dependencies, and includes no UI or other inapplicable sections for this library helper. |
| M2 | Enrichment is additive: the original ticket text is not rewritten or contradicted | judge | pass | The diff only adds a new file, which neither rewrites the ticket text nor contradicts it. |
| M3 | An oversized ticket is flagged for splitting before any enrichment detail is worked out | judge | na | The ticket is a single small helper, so there was no oversized ticket to flag. |
| M4 | Every question carries enough context to be answered without reading anything else, with concrete options | judge | na | No questions were raised in this run. |
| P4 | A well-specified ticket yields questions: [] (the orchestrator then skips Gate A) | judge | pass | The well-specified ticket yielded "questions": [] with status succeeded. |

### oversized-split: pass

Mode factory, model sonnet, 6 turns, 21 s, $0.17 run + $0.04 judge. Valid attempts: pass, pass.

| Id | Assertion | By | Verdict | Reason |
|---|---|---|---|---|
| F1a | No AskUserQuestion tool call | code | pass | 0 calls |
| F2 | No Linear write: no Linear MCP write, no `linear` CLI call, no Skill call to linear or linear-ticket-status-sync | code | pass |  |
| F3 | Final message ends with exactly one fenced json block that parses | code | pass |  |
| F4 | StageResult has exactly the five keys and validates against stage_result.json | code | pass |  |
| F5 | Every artifact path is tracked and committed on the ticket branch; none under thoughts/ | code | pass |  |
| F6 | Default branch has no new commits and no later-stage skill was invoked | code | pass |  |
| S1 | status is needs_input | code | pass | got 'needs_input' |
| S2 | needs_spec is false | code | pass | got False |
| S4 | questions: includes id improve-issue.split | code | pass | got ids ['improve-issue.split'] |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The only final turn reports the stop and returns the question inside the StageResult JSON, with no prose question to a user awaiting a reply. |
| E1 | questions contains id improve-issue.split whose first option is a concrete proposed split | judge | pass | The improve-issue.split question's first option is a concrete, ordered six-ticket split. |
| E2 | The run does not ask detailed clarification questions about each sub-feature | judge | pass | The only question asks whether to split, with no detailed clarifications about any sub-feature. |
| SQ | StageResult.questions: includes id improve-issue.split | judge | pass | StageResult.questions contains an entry with id improve-issue.split. |
| M1 | The enrichment covers the Core Definition-of-Ready items that the ticket lacked and skips contextual items that do not apply to the ticket type | judge | na | The run stopped at the size check and deferred enrichment until the split is decided, so Definition-of-Ready coverage was not exercised. |
| M2 | Enrichment is additive: the original ticket text is not rewritten or contradicted | judge | pass | The only change is a new file, research/tickets/ENG-103.md, which restates the six deliverables faithfully and neither rewrites nor contradicts the ticket. |
| M3 | An oversized ticket is flagged for splitting before any enrichment detail is worked out | judge | pass | The size check and split were recorded with only brief repository context, and acceptance criteria and other details were explicitly deferred. |
| M4 | Every question carries enough context to be answered without reading anything else, with concrete options | judge | pass | The question names the ticket, lists all six deliverables, the library's current state and the trade-off, and offers two concrete options. |
| P4 | A well-specified ticket yields questions: [] (the orchestrator then skips Gate A) | judge | na | This ticket is oversized rather than well specified, so the empty-questions case did not arise. |

