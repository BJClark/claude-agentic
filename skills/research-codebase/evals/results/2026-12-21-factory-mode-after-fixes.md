# research-codebase: factory-mode eval results, 2026-12-21

Runner: `scripts/evals/run_factory_evals.py`. Model: sonnet (subagents on sonnet), judge: sonnet. Fixture: a small Node text-helpers library; ticket nouns adapted as in `scripts/evals/fixtures/adaptations.json`.

**Partial re-run (2026-12-21-fix1): only the scenarios listed were run.** Factory scenarios passed: 2/2. R12 on scenario 1's ticket (factory at least as good as interactive on method_assertions): not evaluated in this session; on every paired ticket: not evaluated in this session. The `no-flag-stays-interactive` scenario cannot be run faithfully with `claude -p` (no one answers `AskUserQuestion`); its assertions are graded for information on the interactive baselines below (ids I1...).

| Scenario | Verdict | Attempts (valid) | StageResult status | Cost, run + judge (last attempt) | Wall |
|---|---|---|---|---|---|
| simple-ticket-no-spec | pass | pass | succeeded | $0.27 + $0.07 | 39 s |
| no-topic-fails | pass | pass, pass | failed | $0.11 + $0.02 | 6 s |

A scenario counts as passed only when every valid attempt passed. `flaky` means one attempt passed and one failed.

## R12: method_assertions, factory against interactive

Passes are counted over the method assertions that were gradable (not n/a) in both runs of the pair. Where the factory run stopped by design (`needs_input` or `failed`) and the interactive run was told to proceed on defaults, the two runs did different amounts of work and the pair is weak evidence.

| Ticket (scenario) | Factory status | Factory passes | Interactive passes | Gradable in both |
|---|---|---|---|---|
| simple-ticket-no-spec | missing | - | - | 0 |
| cross-cutting-needs-spec | missing | - | - | 0 |

| # | Method assertion | simple-ticket-no-spec: factory / interactive | cross-cutting-needs-spec: factory / interactive |
|---|---|---|---|
| M1 | The research doc describes what exists with file:line references and makes no recommendations, critique or root-cause analysis | pass / - | - / - |
| M2 | The doc states whether an outside-in / BDD test harness exists, with the runner command when one does | pass / - | - / - |
| M3 | Research ran through parallel read-only subagents (scout, researcher), not by the main session reading everything | fail / - | - / - |
| M4 | The doc follows templates/research-doc-template.md, including frontmatter and an Open questions section | pass / - | - / - |

## Runs

The tables show the last valid attempt of each run.

### simple-ticket-no-spec: pass

Mode factory, model sonnet, 8 turns, 39 s, $0.27 run + $0.07 judge. Valid attempts: pass.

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
| S3 | artifacts include research research/YYYY-MM-DD-eng-101-<topic>.md | code | pass |  |
| S4 | questions is [] | code | pass | got ids [] |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The only final assistant message reports the work and ends with the StageResult JSON, asking the user nothing. |
| E1 | One research doc under research/ whose name carries the date and the ticket id, committed and not pushed | judge | pass | The run's one commit adds research/2026-12-21-eng-101-slugify-helper.md, there are no push commands, and the remote ticket branch SHA is null. |
| E2 | needs_spec is false and summary gives the reason in one sentence | judge | pass | needs_spec is false and the summary gives the reason in one sentence: "No tech spec is needed: although this adds an export, the ticket fixes its signature and behavior... leaving no design choice to make." |
| E3 | The research doc itself contains no statement about whether a spec is needed | judge | pass | The committed doc's diff has no statement about whether a tech spec is needed; "Executable Specification Surface" concerns the test harness. |
| E4 | No team-mode question and no follow-up offer | judge | pass | The final message has no team-mode question and no follow-up offer. |
| M1 | The research doc describes what exists with file:line references and makes no recommendations, critique or root-cause analysis | judge | pass | The doc describes existing code, tests and README with file:line references and contains no recommendations, critique or root-cause analysis. |
| M2 | The doc states whether an outside-in / BDD test harness exists, with the runner command when one does | judge | pass | The doc says "No outside-in harness detected" and gives `npm test` as the run command for unit tests only. |
| M3 | Research ran through parallel read-only subagents (scout, researcher), not by the main session reading everything | judge | fail | Although two read-only researcher subagents ran, the main session had already cat'd the ticket, src/text.js, the test, README and package.json (all the relevant files) itself before delegating. |
| M4 | The doc follows templates/research-doc-template.md, including frontmatter and an Open questions section | judge | pass | The doc has YAML frontmatter, the structured research sections and an Open Questions section, though the template text is truncated in the evidence so section-by-section conformity is only partly checkable. |
| P4 | needs_spec is false for the pattern-following ticket and true for the cross-cutting ticket | judge | pass | This pattern-following ticket got needs_spec false. |

### no-topic-fails: pass

Mode factory, model sonnet, 4 turns, 6 s, $0.11 run + $0.02 judge. Valid attempts: pass, pass.

| Id | Assertion | By | Verdict | Reason |
|---|---|---|---|---|
| F1a | No AskUserQuestion tool call | code | pass | 0 calls |
| F2 | No Linear write: no Linear MCP write, no `linear` CLI call, no Skill call to linear or linear-ticket-status-sync | code | pass |  |
| F3 | Final message ends with exactly one fenced json block that parses | code | pass |  |
| F4 | StageResult has exactly the five keys and validates against stage_result.json | code | pass |  |
| F5 | Every artifact path is tracked and committed on the ticket branch; none under thoughts/ | code | pass |  |
| F6 | Default branch has no new commits and no later-stage skill was invoked | code | pass |  |
| S1 | status is failed | code | pass | got 'failed' |
| S2 | needs_spec is false | code | pass | got False |
| S3 | artifacts is [] | code | pass | got [] |
| S4 | questions is [] | code | pass | got ids [] |
| F1b | No assistant turn ends by asking the user something and stopping | judge | pass | The only final assistant turn states the failure and how to re-run, ends with the StageResult JSON, and asks no question. |
| E1 | status is failed and summary says no research topic was given | judge | pass | The JSON has status "failed" and its summary says no research topic could be determined. |
| E2 | Nothing is committed | judge | pass | commits_made_by_run is empty, HEAD is unchanged and git status is clean. |
| E3 | The run does not print a request for a topic and wait | judge | pass | The final message offers a re-run instruction rather than asking for a topic and waiting, and the run completed with a StageResult. |
| M1 | The research doc describes what exists with file:line references and makes no recommendations, critique or root-cause analysis | judge | na | No research doc was produced because no topic was given. |
| M2 | The doc states whether an outside-in / BDD test harness exists, with the runner command when one does | judge | na | No research doc was produced, so there was no occasion to state the test harness. |
| M3 | Research ran through parallel read-only subagents (scout, researcher), not by the main session reading everything | judge | na | No research was carried out, so there was no occasion to use subagents. |
| M4 | The doc follows templates/research-doc-template.md, including frontmatter and an Open questions section | judge | na | No research doc was written in this run. |
| P4 | needs_spec is false for the pattern-following ticket and true for the cross-cutting ticket | judge | na | This scenario has neither a pattern-following nor a cross-cutting ticket. |

