# What a ticket carries

Whoever works the ticket may see nothing but the ticket. Copy the facts into the description; a link is an
extra, never the only place a fact lives.

```markdown
## Problem to solve
<what is wrong or missing, for whom>

**User:** <the person who gets the benefit, in the glossary's words>

## Done when
- [ ] <behaviour someone can check>

## Out of scope
- <what a reader might reasonably add, and shouldn't>

## Design rule
<the rule this ticket depends on, quoted, then where it comes from> | None found

## Order and size
**Depends on:** <ticket ids, and what each one provides> | Nothing
**Areas:** <files or directories likely to change> | Unknown

## Decided
- **Known problems nearby:** Leave | Fix <which> | Ask
- <any other choice already made>: <the choice, and why>
```

## Filling it

- **User** and **Done when**: from the plan, story map or BDD scenarios. A list of implementation steps is not a
  done criterion.
- **Out of scope**: name what the neighbouring tickets own, and the obvious extension the plan leaves out.
- **Design rule**: from accepted records in `research/decisions/`, an approved tech spec, or the project's
  content. Quote the rule itself. If the ticket turns on a choice nobody has made, that is an open question, not
  a rule.
- **Areas**: look in the code. Without the code, write `Unknown`.
- **Decided**: settle here what would otherwise come up when the plan is approved. **Known problems nearby**
  defaults to `Leave`: a bug or failing check near the work is reported, not fixed. Use `Fix` only for a named
  problem the user chose to include, and `Ask` only when the user wants to decide at plan approval.

## Questions

Collect the open questions across all tickets and ask them together, each with a recommended answer. A ticket
with an unanswered question can be created in Backlog, with the question under **Decided** as `Open: <question>`.
It is not safe to start.
