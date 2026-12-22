---
date: 2026-12-18T10:00:00-08:00
researcher: factory
branch: eng-107-conflict
repository: factory-sandbox
topic: "ENG-107: slug helpers"
tags: [research, codebase, slugs]
status: complete
last_updated: 2026-12-18
---

# Research: ENG-107 reversible slugs

## Research Question

What slug-related code exists?

## Summary

None. `src/text.js` exports `titleCase` (`src/text.js:8-14`) and `truncate` (`src/text.js:22-26`) only. There is no `slugify`, no `unslugify`, no storage, and no module-level state: both existing helpers are pure functions. Tests are in `test/text.test.js`, run with `npm test`.

## Testing harness

No outside-in / BDD harness. Runner: `npm test`.

## Open questions

- None about the code as it stands.
