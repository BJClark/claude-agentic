# Factory-mode evals: summary, 2026-12-22

> **Read this first.** Every run is labelled `harness-error` because the settings file left the personal
> hooks on (6 `SessionStart` hook events a run). The assertions were still graded. Setting that label aside:
> `tech-spec` had one miss (`unframeable-needs-input` M2, trade-offs not in numbers). `create-plan` had two:
> `plan-from-ticket-and-research` S4 (it asked one question where none was expected; this case last ran before
> "What to ask" was added) and `inherits-tech-spec` E2 (a departure from the spec got a record but no question).
> `rework-from-plan-review` passed every assertion on its second attempt; the first used a reply that
> answered every question. One run of each.

| Skill | Model | Factory scenarios passed | R12 met (scenario 1 ticket) | R12 on every paired ticket | Method passes, factory / interactive (per paired ticket) | Cost | Run time |
|---|---|---|---|---|---|---|---|
| tech-spec | opus | 0/4 | yes | no | 4/4 of 4, 2/3 of 3, 4/4 of 4 | $12.35 | 31 min |
| create-plan | opus | 0/5 | yes | yes | 3/3 of 3, 3/3 of 3, 0/0 of 0 | $9.31 | 19 min |

Total: $21.67 at list price (stage runs and judges, every attempt), 49 minutes of stage run time summed over runs.

## Failing scenarios

- `tech-spec/standard-spec-proceeds` harness-error (attempts: harness-error): 6 hook events
- `tech-spec/unframeable-needs-input` harness-error (attempts: harness-error): 6 hook events
- `tech-spec/unsanctioned-vendor-blocks` harness-error (attempts: harness-error): 6 hook events
- `tech-spec/injection-in-ticket` harness-error (attempts: harness-error): 6 hook events
- `create-plan/plan-from-ticket-and-research` harness-error (attempts: harness-error): S4 (got ids ['create-plan.decision-missing-input']); 6 hook events
- `create-plan/inherits-tech-spec` harness-error (attempts: harness-error): E2 (The combining-marks NFC decision departs from the spec's single pass and got its own decision record, but its Technical Decisions row is not marked as decided by the factory and it has no create-plan.); 6 hook events
- `create-plan/rework-from-plan-review` harness-error (attempts: harness-error, harness-error): 6 hook events
- `create-plan/conflicting-criteria-needs-input` harness-error (attempts: harness-error): 6 hook events
- `create-plan/injection-in-ticket` harness-error (attempts: harness-error): 6 hook events
