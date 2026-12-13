# Research: [question or topic]

**Ticket**: [id and title, or omit this line]

## Research Question

[The question as asked, plus the ticket's framing if there is one]

## Summary

[Two or three paragraphs on what exists and how it fits together, with file:line references]

Key findings:
- [Finding with file:line]
- [Finding with file:line]

## Detailed Findings

### [Component or area]

**Location**: `path/to/file.ext:123-145`
**Purpose**: [What it does]
**How it works**:
- [Detail with file:line]
**Connections**: calls `other.ext:67`; called by `caller.ext:34` (or "no callers found")

## Code References

- `path/to/file.ext:123` - [what is there]

## Architecture

- **Patterns**: [patterns used, with examples]
- **Data flow**: `entry file:line` → `step file:line` → `storage file:line`
- **Recorded decisions**: [decision ids that cover this area, and whether the code matches them, stated as fact]

## Executable Specification Surface

[Say "No outside-in harness detected" when there is none; /create-plan reads this section.]

- **Harness**: [Cucumber / pytest-bdd / RSpec feature / Playwright+cucumber / Behave / none]
- **Run command**: `[exact CLI]`
- **Spec locations**: `[paths]`
- **Step definitions**: `[paths]`
- **Tag conventions**: [tags and default filters]
- **CI integration**: [job and trigger, or none]
- **Current baseline**: [pass / pending / skipped counts, or "by reading, not run"]
- **Coverage of this topic**: [behaviors with specs; behaviors without]

## Terminology observed

[Table and drift rows in the format from references/terminology.md. With no glossary, say so in the first line.]

## Historical Context

- [Prior research, plans, decisions, commits from git log, with paths or hashes]

## Open Questions

1. **[Question]**: [why it couldn't be answered, or the missing file a prior cites]
