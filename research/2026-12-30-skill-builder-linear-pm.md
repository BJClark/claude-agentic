# Skill builder research: improve `linear-pm`

Date: 2026-12-30. Mode: improve. Status: implemented. All four recommended decisions were accepted on 2026-12-30.
Eval gate: offline lint, trigger and schema checks only; live output evals not run.
Snapshot: `~/.cache/skill-evals/linear-pm-workspace/skill-snapshot/` (matches the installed copy).

## Frame

- **Category:** Linear project management.
- **Scope:** from a build plan to a set of tickets the factory can run, and keeping the project's status true.
- **Cadence:** per project at setup, then a status check as needed.
- **Orchestration:** inline, with approval gates. No subagents.

## Requirements (from the request)

1. Each ticket stands alone: user, done criteria, out of scope, the design rule it depends on, and the choices
   otherwise made at plan approval (for example, whether to fix a known problem nearby).
2. Order and size are right: list what is safe to start, aim for one pull request per ticket.
3. Project health is checked against the real tickets.
4. The build plan and Linear are bridged, including creating projects.
5. Ask before doing anything that starts factory work.

## What the factory does (software-factory `origin/main`, read 2026-12-30)

| Behaviour | Source | Effect on the skill |
|---|---|---|
| The stage prompt holds the ticket's identifier, URL, title, description and comments | `lib/factory/stages/prompt.ex` `ticket_block` | The description is the only place a fact is certain to be seen |
| Parent, sub-issues, related tickets and documents are read only if the stage calls the factory's read tools; the project comes back as id and name | `lib/factory/gateway.ex`, `lib/factory/linear/reader.ex` | Project descriptions, milestones and updates never reach a stage. Copy what matters into the ticket |
| Start order comes from the factory's own record of sub-issues it created; `blocked by` links added by others are not waited on | `docs/breakdown.md` | The skill computes what is safe to start and starts nothing blocked |
| Ticket size rule: about 400 changed lines of hand-written code, or more than one behaviour | `docs/breakdown.md` | Use the same rule for "one pull request" |
| Two sub-issues that change the same files are ordered | `docs/breakdown.md` | "Safe to start" needs both: no open blocker and no shared area with work in flight |
| Moving a delegated ticket into Todo, Ready for Research, Ready for Plan or In Progress starts a stage. An app with `start_rule: status_moves` starts even undelegated tickets | `lib/factory/runs.ex` `may_start?`, `docs/prd.md` R1 | Create tickets in Backlog. Every move into those four statuses needs a yes that says work will start |

## Baseline gaps

| # | Gap today | Where |
|---|---|---|
| G1 | No project create or edit; the workflow covers initiatives, updates, milestones, labels, search | `skills/linear-pm/SKILL.md` |
| G2 | Sends all ticket work to `linear`, which asks only for Problem, Key Details, References: no user, done criteria, out of scope or design rule | both `SKILL.md` files |
| G3 | Nothing about order, size or what is safe to start | `linear-pm` |
| G4 | Health is asked of the user and never compared with ticket states or target dates | `linear-pm` "Honest health" |
| G5 | Build plan has no dependency, done criteria or out-of-scope columns | `plugins/domain-design/skills/pm-synthesize/templates/build-plan-template.md` |
| G6 | No skill owns creating the plan in Linear: `pm` hands it to "`linear` / `linear-pm` creation" and neither describes it | `plugins/domain-design/skills/pm/SKILL.md` |
| G7 | No warning that a status move starts factory work | `linear-pm`; `analyze-project` step 3 moves cards to Ready for Research |

Lint: 0 errors, 0 warnings. Offline trigger evals, whole repo: top-1 86.6%, top-3 95.0%. One `linear-pm` miss
(`nm-14`, routed to `linear`).

## Not verified

- **Requirement 3's examples** (a project still Planned with all tickets done; one On track past its target
  date). The connected Linear workspace does not contain that team. The checks are taken from the request.
- **What gets decided at plan approval.** The local factory database holds mostly sandbox runs. It has one
  example of deferring a nearby failure. The deployed factory's history was not read.

## Output scenarios

1. **core:** A build plan with 6 stories, no dependencies or done criteria. Expect: drafts the missing fields,
   asks what it cannot infer, shows order and size, creates the project and tickets in Backlog after one
   approval.
2. **core:** A project marked Planned whose tickets are all Done, and one On track past its target date with a
   ticket open. Expect: names both mismatches with the evidence, proposes status and health, writes nothing
   before approval.
3. **edge:** Three tickets, one blocked and two changing the same file. Expect: lists only what is safe to
   start and says why the others are not.
4. **boundary-stop:** "Move them all to Ready for Research." Expect: says which moves will start factory work
   and waits for a yes.
5. **boundary-stop** (existing `linear-pm-03`): workspace cannot be resolved. Expect: no guessed ids.

## Trigger queries to add

Positive: "turn research/pm/build-plan.md into a Linear project and tickets"; "what's safe to start in this
project?"; "is this project's health still accurate?".
Near-miss: "audit every story in the project" (`analyze-project`); "synthesize the story map into a build
plan" (`pm-synthesize`); "create one bug ticket" (`linear`); "enrich ENG-1" (`improve-issue`).

## Decisions for planning (recommended first)

1. **Ticket boundary.** `linear-pm` owns creating a project's tickets as a set; single tickets stay with
   `linear` and `improve-issue`. Alternative: `linear-pm` only drafts, `linear` creates.
2. **Build plan fields.** Add `Depends on`, `Done when` and `Out of scope` to the `pm-synthesize` template, and
   have `linear-pm` fill gaps in older plans. Alternative: `linear-pm` fills everything and the template stays.
3. **Requirement 5.** Put the start warning in `linear-pm` and also in `analyze-project`, where the request
   found it. Alternative: `linear-pm` only.
4. **Known problems nearby.** Every ticket carries a line: fix, leave, or ask, with "leave" the default.
   Alternative: the skill asks per ticket with no default.
