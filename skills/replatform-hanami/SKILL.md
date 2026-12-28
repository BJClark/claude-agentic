---
name: replatform-hanami
description: >-
  Orchestrates a full replatform of an external legacy application to Explicit
  Architecture on Hanami slices (DDD + Ports & Adapters + Onion + Clean + CQRS).
  Characterizes the legacy app read-only, runs DDD discovery, maps bounded
  contexts to Hanami slices, builds characterization and architecture test
  strategies, creates a prioritized backlog, and drives one context at a time
  via qrspi with independent QA verification. Use for large cross-language
  replatforms to Hanami (e.g. "replatform this app to Hanami", "migrate legacy
  app to Explicit Architecture"). Do not use for small refactors, single-feature
  plans (use create-plan), or same-language cleanups.
compatibility: Uses git, Linear MCP, and DDD/qrspi skills; optional loop scheduling and QA subagent delegation.
metadata:
  category: specialized
  arguments: "[legacy-app-path | repo-url]"
  recommended-tier: high
---

# Replatform to Hanami (Explicit Architecture)

Coordinate a multi-session replatform onto the stack in [references/explicit-architecture-hanami.md](references/explicit-architecture-hanami.md), preventing silent behavior drift and premature `"done"` declarations.

```text
Phase 0 (once): Characterize (RO) → ddd → Slice mapping → Test strategy → Backlog & tickets
Phase 1 (loop): Pick single active context → qrspi → Linear Done? → QA both suites → verified-done
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Legacy app is read-only** | Never modify local or cloned legacy source; clone repos into `thoughts/shared/replatform/<slug>/legacy-source/`, never `/tmp`. |
| **Two test suites required** | Characterization tests prove behavioral parity; architecture tests prove stack boundaries ([references/test-strategy.md](references/test-strategy.md)). |
| **Independent QA gate** | Linear `Done` is not proof—confirm both suites actually pass before marking `verified-done`. |
| **Menu, not checklist** | Avoid forcing CQRS, event sourcing, or ledgers onto CRUD-shaped contexts. |
| **One active context** | Keep exactly one `active` row in `thoughts/shared/replatform/<slug>.md` ([references/backlog-schema.md](references/backlog-schema.md)). |
| **Onboarding runs once** | Once the backlog file exists, resume directly in Phase 1. |

## Workflow

### Entry & resume
- **Do**: Derive slug (final path segment, strip `.git`, lowercase, non-alnum → `-`). Require source path/URL if absent. If backlog exists, surface any `halt` and stop, else jump to **Phase 1**. If `research/ddd/0*.md` already exists on a fresh start, confirm it belongs to this replatform.

### Phase 0: Onboarding (one-time, inline gates)
1. **Characterize**: Inspect stack, modules, integrations, candidate subdomains, and runnable test/CLI/server hooks. Save via `write-artifact` (`template: research`) to `research/YYYY-MM-DD-replatform-hanami-characterization-<slug>.md` and confirm.
2. **DDD discovery**: Invoke `ddd` on characterization doc; verify `06-canvases.md` and `plans/*.md` exist before continuing.
3. **Slice mapping**: Using [references/explicit-architecture-hanami.md](references/explicit-architecture-hanami.md), decide layers (§15/§16), null-object ports (§4), event-sourcing (§10), and ledger/atomicity (§11/§12). Save `research/YYYY-MM-DD-replatform-hanami-mapping-<slug>.md` and confirm.
4. **Test strategy**: Follow [references/test-strategy.md](references/test-strategy.md)—capture characterization fixtures, define architecture tests, inject requirements into each plan, confirm batch.
5. **Backlog & tickets**: Core-first order → create Linear tickets (`In Plan`), record `**Linear Ticket**: <ID>` in each plan, write `thoughts/shared/replatform/<slug>.md` (first `active`, rest `pending`).

### Phase 1: Drive loop (1 turn per step)
- **Do**: Pick the single `active` context (if none `active`/`pending`, mark `halt: terminal` & `backlog_state: complete`). Dispatch `qrspi <ticket>`. Re-fetch Linear status: non-Done → log & end turn; halted → surface & stop; `Done` → run `qa-engineer` on `spec/characterization/<context-slug>/` + architecture tests. Pass → `verified-done` & advance; Fail → keep open and ask re-dispatch / override / pause. End with a 1-line progress summary.
