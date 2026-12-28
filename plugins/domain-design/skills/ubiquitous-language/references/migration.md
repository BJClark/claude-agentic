# Migrating to the YAML glossary

Two one-time moves: an old-format `research/ubiquitous-language.md` into `research/glossary/`, and a jeff fallback (`.jeff/glossary/`, `.jeff/decisions/`) into `research/`. Both ask before changing anything.

## Old markdown glossary

**Detect.** `research/ubiquitous-language.md` exists, `research/glossary/index.yml` doesn't, and the file has term tables (a header row like `| Term | Definition | Aliases to avoid | Source |`) under `## <scope>` headings.

**Confirm** with AskUserQuestion. Brief: how many scopes and terms you found, and what will happen. Options:
- **Migrate now** (recommended): convert the tables into scheme files and regenerate the markdown as the index
- **Skip this run**: leave the file untouched and stop; the YAML workflow can't run alongside an unmigrated glossary without creating a second copy

**Back up first.** If the file has uncommitted changes or isn't tracked by git, copy it to `research/ubiquitous-language.pre-migration.md` before touching it. If it's committed and clean, git already holds the original.

**Map each `## <scope>` heading to a scheme** named with the scope's lowercase slug (`## Billing` becomes `scheme: billing`, `title: Billing`). Authority is `ddd` if any of its terms are sourced from a DDD canvas, otherwise `glossary`.

**Map each table row to a concept:**

| Markdown | YAML |
|---|---|
| **Term** (strip `**`) | `prefLabel`; `id` is `<scheme>/<slug of the term>` |
| Definition | `definition` |
| Aliases to avoid (comma-separated) | `hiddenLabel` list |
| Source `this file` | `source: research/ubiquitous-language.md` |
| Source a path, e.g. `research/ddd/06-canvases.md (authoritative)` | `source:` the path without the note; if the path no longer exists, keep it and add `editorialNote: "source path not found during migration"` |
| (no column) | `status: accepted` |

**Other term-like tables** (a first column such as State, Event, Actor, or Role, plus Definition) map the same way, with `kind` set from the table: `event` for states and lifecycle events, `actor` for actors and roles.

**Relationships** lines such as "A **Customer** has one or more **Users**" become `related` links between the two concepts (both directions).

**History** lines (`- 2026-04-24 — split account into Customer / User`) are kept verbatim in the index's History section. Where a line names a term, also add it as a quoted `historyNote` on that concept, reformatted as `"2026-04-24: split account into Customer / User"`.

**Flagged ambiguities** and **Example dialogue** move into the index unchanged; Step 4c rewrites the dialogue later only if that run changes accepted terms.

**No retroactive decisions.** Past resolutions stay in History; only resolutions made from now on become decision records.

**Then** write `index.yml`, regenerate the markdown from `templates/human-index.md`, append the History line `"YYYY-MM-DD — migrated N terms in M schemes to research/glossary/"`, and run Gate 1 before continuing with the normal Step 1.

## jeff fallback

**Detect.** `.jeff/glossary/` (and possibly `.jeff/decisions/`) exists. jeff writes there only when `research/` has no glossary.

**Confirm** with AskUserQuestion. Options:
- **Move into research/** (recommended): copy the scheme files into `research/glossary/` and merge their entries into `index.yml`; copy decision records into `research/decisions/`
- **Keep using .jeff/ for now**: read them as the glossary this run and write back there

A scheme slug that already exists in `research/glossary/` is not overwritten: compare the two, add the missing concepts to the `research/` copy, and ask about any concept whose definition differs (as a Drift question).

After copying, run Gate 1 on `research/glossary research/decisions`, then ask whether to remove the `.jeff/` copies. Recommend removing them, because two copies drift apart; jeff reads `research/glossary/` when it exists.
