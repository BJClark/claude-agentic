---
date: 2026-11-29
kind: research
status: approved
plan: plans/2026-11-29-ontology-lifecycle.md
---

# Skill Research: ubiquitous-language (improve mode)

## Use Cases
1. **First run after a design chat**: "/ubiquitous-language billing", "build a glossary for billing", "we keep using different words for the same thing". Writes `research/glossary/billing.yml` and `research/glossary/index.yml`, one decision record per resolved conflict (through write-artifact), and `research/ubiquitous-language.md` as the human index; Gate 1 passes.
2. **Re-run over an existing glossary**: loads `index.yml` and the schemes, classifies chat terms against `prefLabel` / `altLabel` / `hiddenLabel`, and is additive (append `historyNote`, deprecate rather than delete, ids preserved).
3. **Migration**: an old-format `research/ubiquitous-language.md` (tables under `## <scope>` headings), or a `.jeff/glossary/` fallback, is converted after the user confirms; History lines become `historyNote` entries.
4. **Same word, two contexts** (anti-pattern to avoid: merging them): two concepts in two schemes linked by `closeMatch`.

## Category / Framing / Cadence / Orchestration
Workflow Automation · problem-first · turn-based iterative · single agent

## Baseline (HEAD snapshot, ~/.cache/skill-evals/ubiquitous-language-workspace/skill-snapshot/)
Two opus runs on a sample billing conversation (ambiguity `account`, synonymy shipment/delivery/dispatch, drift `order` vs canvas `Purchase Request`), answers simulated with the recommended option:
- **G1 Second glossary.** With `research/glossary/*.yml` present, the run never read it and wrote a separate markdown glossary beside it ("a second, separate glossary"). Exactly the rot decision `2026-11-29-scheme-per-file` exists to prevent.
- **G2 No decisions.** Both runs resolved 3–4 conflicts and recorded none as decisions.
- **G3 No validation.** Nothing checks the output.
- **G4 Cross-context case left open.** Both runs flagged "Purchase Request is pre-approval but the chat's order continues through shipping" as an open tension; the YAML already modelled it as `billing/purchase-request` `closeMatch` `fulfillment/order`.
- **G5 Canvas found only by judgment.** The snapshot's glob never matches `06-canvases.md`; opus read it anyway. (Glob fixed in Phase 1.)
- **Static findings.** "Ultrathink" header; `TodoWrite`; unguarded `git` injection and no pre-approval for `git`/`ls`/`head` (can abort on load); no `Skill` tool for write-artifact and no Bash rule for the checker; examples cite non-existent `research/ddd/billing-bounded-context.md`, `fulfillment-bounded-context.md`, `billing-bc.md`; Guideline 6 ("one file") contradicts decision `2026-11-29-scheme-per-file`.
- **Reader compatibility (researcher sweep).** grill-me (`SKILL.md:76,95,193,204`), improve-codebase-architecture (`:33,61,150,187,200,203`) and its `references/INTERFACE-DESIGN.md:36,77` read term meanings from the markdown's prose; a bare index would make them silently find nothing. improve-codebase-architecture `:150` also writes terms inline, bypassing the hub (fix in its own run).

## Requirements
- **Trigger**: user-typed `/ubiquitous-language [scope]` and model-invoked on glossary/terminology drift. **Input**: optional scope = scheme slug. **Output**: `research/glossary/<scheme>.yml`, `research/glossary/index.yml`, `research/decisions/YYYY-MM-DD-<slug>.md`, `research/ubiquitous-language.md` (human index + generated "Terms at a glance" table). **Tools**: Read, Grep, Glob, Write, Edit, AskUserQuestion, Skill (write-artifact), Bash for git/ls and the bundled checker.
- **Decision points**: every Drift/Ambiguity/Synonymy (Brief-then-Ask); migration confirmation; `.jeff/glossary/` migration offer; scheme placement when a term could belong to two schemes; the round cap (continue / stop and defer).
- **Fragile steps** (precise): YAML shape and field names (per `references/ontology-contract.md`); index upkeep; decision emission args; Gate 1 command; never deleting a concept; migration mapping.
- **Judgment steps** (heuristics): which nouns are domain terms; classification; recommending the canonical term; which scheme a term belongs to.
- **Settled with the user (2026-11-29)**: the human index keeps a generated term table so current readers keep working; model stays `opus`, Ultrathink header dropped, effort unset.
- **Canvas terms** are written into the scheme without asking (authority order decision), `source: research/ddd/06-canvases.md#<context>`; chat never redefines them.

## Loop Design (turn-based iterative)
- **Stop condition**: no unresolved Drift/Ambiguity/Synonymy in scope and Gate 1 exits 0; or the user picks "stop and defer".
- **State artifact**: the glossary itself (`index.yml` + schemes); deferred conflicts persist as `status: proposed` concepts with an `editorialNote: "deferred: …"`.
- **Re-entry detection**: `research/glossary/index.yml` exists → incremental mode; old-format markdown without `index.yml` → migration branch.
- **Round cap**: at most 6 conflict questions per round, then AskUserQuestion: keep resolving / stop and defer the rest.
- **Self-verification**: the independent Gate 1 checker; up to 3 fix-and-recheck attempts, then report the remaining errors.
- **Forbidden**: deleting concepts or decision records; editing a decision's reasoning (supersede instead). **Model**: opus (judgment-heavy; a human gates every resolution).

## Evals
- Output scenarios (simulated answers = recommended option):
  1. **first-run**: fresh repo + canvas + sample conversation → `billing.yml` and `index.yml` exist; Gate 1 passes; ≥3 decision records whose `affects` ids all exist in the scheme; `billing/purchase-request` has `hiddenLabel` containing `order` and a canvas `source`; `account` is a hiddenLabel of both Customer and User; `research/ubiquitous-language.md` links `glossary/billing.yml`.
  2. **rerun-existing-yaml**: repo with the valid fixtures → every original concept id still present, no duplicate prefLabels within a scheme, `fulfillment/order` keeps its `closeMatch`, no second markdown glossary with its own term tables beyond the generated one, Gate 1 passes.
  3. **migrate-markdown**: repo with the baseline's old-format markdown → a migration confirmation is asked; terms land in `billing.yml`; History lines appear as `historyNote`; markdown rewritten as the index; Gate 1 passes.
  4. **thin-conversation** (should stop): a 2-line chat → prints the "not enough domain material" message and writes nothing.
- Trigger queries: ~20 (10 should / 10 near-miss: grill-me, ddd-define, tech-spec, research-codebase, write-artifact).

## Similar Skills
- grill-me: hands `pending_glossary_updates` to this skill; reads the markdown (keep working via the generated table).
- improve-codebase-architecture: its `references/LANGUAGE.md` becomes the shipped `arch` scheme in its own run.
- jeff `research`: propose → confirm → act pattern, mirrored in migration confirmation.
- write-artifact: emits decision records; returns one line to check for `Error:`.
