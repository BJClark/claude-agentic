---
name: debug-issue
description: >-
  Investigates bugs and runtime failures read-only across logs, database state,
  error traces, and git history to identify root cause without editing any
  files. Produces a structured debug report and optionally tests competing
  hypotheses in parallel for ambiguous bugs. Use when something is broken and
  you need diagnosis before fixing (e.g. "debug this error", "why is checkout
  returning 500", "investigate this stack trace"). Do not use for static code
  mapping without a failure (use research-codebase) or browser acceptance QA
  (use qa).
compatibility: Uses git and read-only log/DB inspection commands.
metadata:
  category: research
  arguments: "[issue-description | plan-path | error-output]"
---

# Debug Issue

Diagnose runtime failures from logs, database state, traces, and git history—strictly read-only, without editing source files.

```text
Confirm symptom → Gather evidence (logs / DB / code / git) → Test hypotheses → Structured root-cause report
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Read-only diagnosis** | Never edit source, config, or data—report root cause and ask before handing off to fixes. |
| **Require a symptom** | Ask what failed, error text, and when it last worked if omitted. |
| **Hypotheses first** | State what would confirm or falsify each plausible cause before concluding. |
| **Read files completely** | Avoid slicing away the triggering context in logs or failing modules. |

## Workflow

### 1. Check context & symptom
- **Do**: Check git branch, recent commits, and uncommitted changes; read any supplied plan, ticket, or error output in full.
- **Gate**: Ask for symptom details if missing.

### 2. Investigate
- **Do**: Follow [references/investigation-playbook.md](references/investigation-playbook.md) across logs, DB/runtime state, code paths, and recent git diffs (parallel read-only tracks if supported). For genuinely ambiguous bugs or races, offer competing-hypothesis mode (one track per hypothesis).

### 3. Present debug report
- **Artifact**: Structured report with **What is broken**, **Evidence found** (logs, queries, commits, `file:line`), **Root-cause analysis** (confidence + ruled-out hypotheses), and **Next steps** (ask before changing code). Flag external systems/secrets outside reach.

## Troubleshooting
- **Missing logs or unreachable DB**: Report exactly what could not be inspected and ask the user to share the excerpt.
- **Unclear intermittent bug**: Switch to competing-hypothesis investigation from [references/investigation-playbook.md](references/investigation-playbook.md).
