<!-- Body for write-artifact's `plan` template, which writes the frontmatter (date, git fields, title, ticket, status, kind: plan, then tech_spec, research_doc, decisions) and the `# <title>` heading. Start the body at ## Overview. See references/records.md §1. -->

<!-- Factory mode only, and only when questions[] is not empty: keep this section first. Otherwise delete it. -->
## Questions for plan approval

Each question has an assumed answer, and the plan is written to it. Reply "Approve" to accept them all, or reply with the number of each one to change and your choice.

1. **[The question, with the context needed to answer it]** (`[question id]`)
   - [Assumed option, in full] ← assumed
   - [Alternative, in full]

## Overview
[What we're implementing and why, with the ticket id. Tech spec: `[path]` (decision `[id]`), if any.]

## Current State Analysis
[What exists now, what's missing, key constraints discovered]

## Desired End State
[Specification of desired end state and how to verify it]

### Key Discoveries:
- [Important finding with file:line reference]
- [Pattern to follow]
- [Constraint to work within]

## Technical Decisions
| Decision | Choice | Rationale | Decision ID |
|----------|--------|-----------|-------------|
| [Settled by the spec or an accepted record] | [Choice] | [Settled by …] | [its record id] |
| [Durable choice made here] | [e.g. `lines` as one JSON column] | [Why, over the alternatives] | [new record id] |
| [Plan-local choice] | [e.g. keep the in-memory repository as a test double] | [Why] | — |

## What We're NOT Doing
[Explicitly list out-of-scope items]

## Implementation Approach
[High-level strategy and reasoning]

## Executable Specifications (Outside-In)

Include this section only if the codebase has a BDD / outside-in harness. Otherwise write "No outside-in harness — n/a" and omit Phase 0.

**Harness**: [e.g. Cucumber / pytest-bdd / RSpec feature]
**Run command**: `[exact CLI]`

| Scenario | Spec file | Expected initial failure mode | Gated phase |
|----------|-----------|-------------------------------|-------------|
| [Happy-path checkout] | `features/checkout.feature:12` | Missing step def for "given cart has items" | Phase 1 |
| [Invalid coupon error] | `features/checkout.feature:40` | Route `/coupons/validate` returns 404 | Phase 2 |

## Phase 0: Failing Specifications

### Overview
Write the executable scenarios that describe the target behavior and confirm they fail for the right reason.

### Changes Required:
- Author `.feature` (or equivalent) files listed in the Executable Specifications table
- Wire minimal step-definition scaffolding needed to reach the failing assertion

### Success Criteria:

#### Automated Verification:
- [ ] New specs run without syntax/environment errors: `[exact CLI]`
- [ ] Each new scenario fails with the documented expected failure mode (not an unrelated error)
- [ ] Pre-existing specs still pass: `[exact CLI for full suite]`

#### Manual Verification:
- [ ] Failure messages clearly describe the missing behavior
- [ ] Scenarios reviewed with product/stakeholder for intent

---

## Phase 1: [Capability Name — describe what a user/caller can do after this phase]

### User-Visible Capability
[What new thing a user / caller / downstream system can do after this phase ships. If the answer is "nothing — this is foundation," justify why this horizontal phase is required.]

### Slicing Direction
vertical  <!-- change to: horizontal — [one-line justification] if applicable -->

### Overview
[What this phase accomplishes at the implementation level]

### Changes Required:

#### 1. [Component/File Group]
**File**: `path/to/file.ext`
**Changes**: [Summary]

```[language]
// Specific code to add/modify
```

### Success Criteria:

#### Automated Verification:
<!-- Only commands this repo has (found in Step 2): tests, migrations, type checks, linters. -->
- [ ] [What passes]: `[exact command]`
- [ ] Gated feature spec(s) now pass: `[exact spec command from Executable Specifications table]`

#### Manual Verification:
- [ ] Feature works as expected in UI
- [ ] Performance acceptable under load
- [ ] Edge case handling verified
- [ ] No regressions in related features

**Implementation Note**: After automated verification passes, pause for manual confirmation before next phase.

---

## Phase 2: [Descriptive Name]
[Similar structure...]

---

## Testing Strategy

### Unit Tests:
- [What to test]
- [Key edge cases]

### Integration Tests:
- [End-to-end scenarios]

### Manual Testing Steps:
1. [Specific verification step]
2. [Another verification step]

## Performance Considerations
[Performance implications or optimizations needed]

## Migration Notes
[How to handle existing data/systems]

## Terms introduced/changed
[One row per domain noun the plan introduces or uses differently from the glossary; format and actions in references/records.md §4. Or "None: every term is in the glossary."]
- [term] → [concept id | new in <scheme>] — [none | add hiddenLabel | propose concept | reconcile] — [one-line meaning] ([where in the plan])

## References
- Ticket: `[ID or path]`
- Tech spec: `[path]` · Research: `[path]`
- Decisions: `[ids from the Technical Decisions table]`
- Similar implementation: `[file:line]`
