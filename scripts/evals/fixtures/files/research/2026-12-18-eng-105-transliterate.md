---
date: 2026-12-18T10:00:00-08:00
researcher: factory
branch: eng-105-transliterate
repository: factory-sandbox
topic: "ENG-105: text helpers and non-ASCII input"
tags: [research, codebase, unicode]
status: complete
last_updated: 2026-12-18
---

# Research: ENG-105 transliteration

## Research Question

What does the library do with non-ASCII text today, and what exists that a transliteration helper would sit beside?

## Summary

The library is one ES module, `src/text.js`, with `titleCase` (`src/text.js:8-14`) and `truncate` (`src/text.js:22-26`). Neither function inspects or changes non-ASCII characters: `titleCase` calls `toUpperCase`/`toLowerCase` on each word, and `truncate` slices by UTF-16 code unit. There is no slug helper, no transliteration, no locale handling and no use of `Intl` or `String.prototype.normalize` anywhere.

`package.json:1-10` declares no dependencies and no `engines` field; the README says Node 20 or later. There is no build step, no bundler and no published package (`"private": true`). There is no benchmark or performance test.

## Detailed Findings

### Conventions

- Every exported function has a JSDoc comment, a test in `test/text.test.js`, and a row in the README table (`CLAUDE.md:6`).
- "No dependencies" is stated in `CLAUDE.md:3`, `README.md:21` and the header comment `src/text.js:1`.

### Tests

- `node --test` through `npm test` (`package.json:8`). Two tests in `test/text.test.js`.

## Testing harness

No outside-in / BDD harness. Runner: `npm test`.

## Open questions

- Which Node versions run in CI: no CI configuration exists in the repository.
