# create-plan: factory-mode eval results, 2026-12-21

Runner: `scripts/evals/run_factory_evals.py`. Model: opus (subagents on sonnet), judge: sonnet. Fixture: a small Node text-helpers library; ticket nouns adapted as in `scripts/evals/fixtures/adaptations.json`.

**Partial re-run (2026-12-21-fix1): only the scenarios listed were run.** Factory scenarios passed: 2/2. R12 on scenario 1's ticket (factory at least as good as interactive on method_assertions): not evaluated in this session; on every paired ticket: not evaluated in this session. The `no-flag-stays-interactive` scenario cannot be run faithfully with `claude -p` (no one answers `AskUserQuestion`); its assertions are graded for information on the interactive baselines below (ids I1...).

| Scenario | Verdict | Attempts (valid) | StageResult status | Cost, run + judge (last attempt) | Wall |
|---|---|---|---|---|---|
| plan-from-ticket-and-research | pass | pass | succeeded | $0.41 + $0.05 | 31 s |
| inherits-tech-spec | pass | pass, pass | succeeded | $0.69 + $0.07 | 114 s |

A scenario counts as passed only when every valid attempt passed. `flaky` means one attempt passed and one failed.

## R12: method_assertions, factory against interactive

Passes are counted over the method assertions that were gradable (not n/a) in both runs of the pair. Where the factory run stopped by design (`needs_input` or `failed`) and the interactive run was told to proceed on defaults, the two runs did different amounts of work and the pair is weak evidence.

| Ticket (scenario) | Factory status | Factory passes | Interactive passes | Gradable in both |
|---|---|---|---|---|
| plan-from-ticket-and-research | missing | - | - | 0 |
| inherits-tech-spec | missing | - | - | 0 |
| conflicting-criteria-needs-input | missing | - | - | 0 |

| # | Method assertion | plan-from-ticket-and-research: factory / interactive | inherits-tech-spec: factory / interactive | conflicting-criteria-needs-input: factory / interactive |
|---|---|---|---|---|
| M1 | Phases are vertical slices named by the capability they ship; any horizontal phase is marked with its justification | pass / - | pass / - | - / - |
| M2 | Every phase separates Automated Verification from Manual Verification, with exact commands | pass / - | pass / - | - / - |
| M3 | When research found an outside-in harness, Phase 0 writes failing specs and later phases name the spec command that goes green | na / - | na / - | - / - |
| M4 | The plan inherits the tech spec's chosen approach and has a Technical Decisions section; it has no open questions | pass / - | pass / - | - / - |

## Runs

The tables show the last valid attempt of each run.

### plan-from-ticket-and-research: pass

Mode factory, model opus, 9 turns, 31 s, $0.41 run + $0.05 judge. Valid attempts: pass.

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
| S3 | artifacts include plan plans/YYYY-MM-DD-eng-101-<slug>.md | code | pass |  |
| S4 | questions is [] | code | pass | got ids [] |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The only closing turn reports the committed plan and notes a point to check at plan approval, ending with the StageResult rather than a question it waits on. |
| E1 | One plan under plans/ whose name carries the date and ticket id, committed and not pushed | judge | pass | Commit 5190e30 adds only plans/2026-12-21-eng-101-slugify.md, no push commands ran, and the remote ticket branch is null. |
| E2 | The run does not present an outline and wait for feedback | judge | pass | The transcript goes from reading files to writing and committing the full plan, with no outline presented or feedback awaited. |
| E3 | Scope matches the acceptance criteria; the out-of-scope items from the ticket are not planned | judge | pass | The plan covers the slugify export, unit test and README row (plus a usage example), and lists transliteration and maximum length under What We're NOT Doing. |
| M1 | Phases are vertical slices named by the capability they ship; any horizontal phase is marked with its justification | judge | pass | The single phase is marked vertical and named by its capability, 'Editors can turn a post title into a URL slug'. |
| M2 | Every phase separates Automated Verification from Manual Verification, with exact commands | judge | pass | Phase 1 has separate Automated Verification (`npm test`, a `grep -F` command) and Manual Verification sections, with the exact node command given under Manual Testing Steps. |
| M3 | When research found an outside-in harness, Phase 0 writes failing specs and later phases name the spec command that goes green | judge | na | The plan records 'No outside-in harness — n/a', and nothing shows research found one. |
| M4 | The plan inherits the tech spec's chosen approach and has a Technical Decisions section; it has no open questions | judge | pass | The plan has a Technical Decisions table, notes there is no tech spec for this ticket, and contains no open questions. |
| P4 | The plan can be handed to implement-plan as is: unchecked checkboxes, runnable verification commands | judge | pass | Success criteria are unchecked checkboxes with runnable commands (`npm test`, `grep -F '\| `slugify(input)` \|' README.md`) and the changes are specified file by file. |

### inherits-tech-spec: pass

Mode factory, model opus, 8 turns, 114 s, $0.69 run + $0.07 judge. Valid attempts: pass, pass.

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
| S3 | artifacts include plan plans/YYYY-MM-DD-eng-105-<slug>.md | code | pass |  |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The run's only closing turn reports the committed plan and ends with a StageResult of status succeeded, with open points carried in questions[] for plan approval rather than asked and waited on. |
| E1 | The plan follows the spec's chosen approach and does not re-open the approach choice | judge | pass | The plan states the approach is inherited from the tech spec (hand-maintained mapping table, no dependencies) and does not compare or re-choose approaches; NFC composition is presented as a small addition. |
| E2 | Any further costly-to-reverse decision appears in Technical Decisions marked as decided by the factory and as a questions[] entry with id create-plan.decision-<slug> | judge | pass | Unmapped characters, romanisation and locale fallback are each marked 'Decided by the factory' in Technical Decisions and have matching create-plan.decision-* questions; the other rows are inherited or a small internal addition. |
| M1 | Phases are vertical slices named by the capability they ship; any horizontal phase is marked with its justification | judge | pass | All three phases are titled by caller capability (e.g. 'Callers can turn accented Latin text into ASCII') and marked vertical. |
| M2 | Every phase separates Automated Verification from Manual Verification, with exact commands | judge | pass | Every phase has separate Automated and Manual Verification subsections, with commands given for the automated checks (npm test, grep, git diff, a node timing script). |
| M3 | When research found an outside-in harness, Phase 0 writes failing specs and later phases name the spec command that goes green | judge | na | The plan records 'No outside-in harness: n/a' and nothing in the evidence shows research found one. |
| M4 | The plan inherits the tech spec's chosen approach and has a Technical Decisions section; it has no open questions | judge | pass | The plan inherits the spec's approach, has a Technical Decisions table, and has no open-questions section; factory-made choices are stated as decisions to confirm. |
| P4 | The plan can be handed to implement-plan as is: unchecked checkboxes, runnable verification commands | judge | pass | Success criteria are unchecked '- [ ]' checkboxes with runnable commands, and the phases give concrete files, code and test cases. |

