---
name: SKILL_NAME
description: >-
  THIRD_PERSON_SUMMARY_OF_WHAT_IT_DOES. Use when TRIGGER_CONDITIONS (e.g.
  "natural phrase 1", "natural phrase 2"). Do not use for ADJACENT_TASK (use
  ADJACENT_SKILL).
compatibility: OPTIONAL_EXTERNAL_CLIS_OR_MCPS
metadata:
  category: CATEGORY
  arguments: "[ARGUMENT_HINT]"
---

# SKILL_TITLE

PURPOSE_IN_1_TO_2_SENTENCES: what the skill produces and why it matters.

```text
Quick: INPUT → STEP_1 → STEP_2 → ARTIFACT
Full:  INPUT → LOAD_PRIORS → STEP_1 → GATE → STEP_2 → ARTIFACT → HANDOFF*
```

## Sizing: Quick vs Full

*(Omit this table for simple single-path skills.)*

| Path | When to use | What changes |
|---|---|---|
| **Quick** | Small, clear scope | Skip fan-out and optional artifacts; single review gate |
| **Full** | Multi-step, ambiguous, or high-risk | Load all priors, run checks, confirm intermediate gates |

## Rules & Inline Contracts

Fold the 20% most-violated invariants from `references/` directly here so they hold even if an agent skips opening a reference file.

| Rule | Exact Contract / Why |
|---|---|
| **RULE_1** | EXACT_CONTRACT_AND_RATIONALE |
| **RULE_2** | EXACT_CONTRACT_AND_RATIONALE |

## Workflow

### 1. FIRST_STEP
- **Do**: Exact commands for fragile steps; heuristics for judgment steps.
- **Gate**: Concrete evidence + tailored options (recommended first), never generic yes/no.
- **Artifact**: Expected output path (link [templates/TEMPLATE.md](templates/TEMPLATE.md) if bundled).

### 2. SECOND_STEP
- **Do**: ACTION
- **Artifact**: OUTPUT

## Troubleshooting
- **FAILURE_SEEN_IN_BASELINE**: Concrete fix or escalation path.
