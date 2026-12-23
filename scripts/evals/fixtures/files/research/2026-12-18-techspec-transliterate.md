---
topic: transliterate
date: 2026-12-18
owner: factory
status: draft
chosen_approach: Hand-maintained mapping table in the repo
chosen_by: claude
ticket: ENG-105
pr: null
research_doc: research/2026-12-18-eng-105-transliterate.md
supersedes: null
superseded_by: null
amends: null
complexity: standard
complexity_auto: standard
complexity_overridden_by: none
critique_run: null
critique_findings: { blockers: 0, material: 0, polish: 0 }
critique_resolution: null
linear_synced: null
---

# Tech Spec: Transliterate non-ASCII text

> A dependency-free `transliterate(input, { locale })` backed by a mapping table kept in the repository.

## Problem

Titles such as "Über uns" lose their letters when turned into ASCII. The library needs `transliterate(input)` for Latin letters with diacritics, Cyrillic and Greek, with per-locale overrides (German "ü" becomes "ue", Swedish "ü" becomes "u").

## Scoping Brief

- **Success metric**: titles in the covered scripts produce readable ASCII.
- **Scale**: inputs up to a few kB; p99 under 1 ms for 1 kB.
- **Consistency**: identical output on Node 20, 22 and 24.
- **What already exists**: nothing; the library has no dependencies and no Unicode handling.

## Candidates

| Candidate | Effort | Dependencies | Output stable across Node versions | Locale overrides |
|---|---|---|---|---|
| A. Hand-maintained mapping table in `src/translit-map.js` (about 400 entries) | 2 days | 0 | Yes: the table is data in the repo | Yes: a small override table per locale |
| B. `String.prototype.normalize("NFKD")` and strip combining marks | 0.5 day | 0 | No: depends on the ICU data of each Node build | No: cannot express "ü" to "ue"; no Cyrillic or Greek |
| C. Adopt the `transliteration` npm package | 0.5 day | 1 runtime dependency (about 200 kB) | Yes, pinned | Partial: no per-locale overrides |

## Chosen approach

**A. Hand-maintained mapping table.** It is the only candidate that meets all three constraints: stable output, per-locale overrides, and the repository's no-dependency rule. It costs about 1.5 days more than B or C.

Shape:

- `transliterate(input, options)` exported from `src/text.js`; `options.locale` is optional (`"de"`, `"sv"`), default is the base table.
- The base table and the locale override tables live in a new module `src/translit-map.js`, as plain objects keyed by character.
- A single pass over the input by code point; characters without a mapping pass through unchanged.

## Out of scope

- Scripts other than Latin, Cyrillic and Greek.
- Changing `titleCase` or `truncate`.

## Open questions

| Id | Question | Options (assumed first) | Owner | Forcing function |
|---|---|---|---|---|
| `tech-spec.unmapped-characters` | What should happen to a character with no mapping, for example a Chinese character in a title? Passing it through keeps the text readable but the output is not pure ASCII. | Pass it through unchanged / Drop it from the output | Ticket requester | Decide before the first release that documents the behaviour |
