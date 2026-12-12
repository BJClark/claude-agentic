# The walk

The brief for the Step 2 walker and the shape it returns. Send the brief as written, with the bracketed parts filled in; the walker has no other context.

## Contents
- Brief
- Candidate schema
- Verifying the result

## Brief

```
Walk the code [under <scope> | across the repo]. Explore organically and note where
you feel friction. You are looking for deepening opportunities: places where a
cluster of shallow modules should become one deep module behind a small interface.

Vocabulary (use these words; avoid component, service, API, signature, boundary):
<the arch concepts: prefLabel — one-line definition, from glossary/arch.yml>

Domain names (name candidates with these, not with class names):
<project glossary: prefLabel → concept id, plus hidden labels to avoid; or "none">

Do not propose these; they were rejected before:
<one line per rejected decision: id — title — the modules it names; or "none">

Already decided (stay consistent with these):
<accepted decisions that touch the scope: id — title; or "none">

Bounded contexts: <context names and their modules from research/ddd/06-canvases.md,
or "none: leave bounded_context_conflict null">

Change frequency: run `git log --since=6.months --name-only --format= -- <scope> |
sort | uniq -c | sort -rn | head -20` and use it in the ranking. If history is too
short to mean anything, say so and rank by leverage over effort.

Look for:
1. Clusters of shallow modules. Apply the deletion test: if a module were deleted,
   would complexity vanish (a pass-through, a candidate) or reappear across N callers
   (earning its keep)?
2. Pure functions extracted for testability while the real bugs live in how they are
   called (locality lost).
3. Modules that leak across their seams.
4. Modules that are hard to test through their current interface.
5. Concepts that take several files to understand.

For each candidate, cite evidence for every claim: file:line for pass-through
methods, and a grep count for "only N callers" or "nothing calls X". Return JSON,
at most 8 candidates, ranked by (leverage × change frequency) / effort. Return an
empty list if nothing qualifies; don't pad.
```

## Candidate schema

| Field | Content |
|---|---|
| `name` | Domain name plus shape, e.g. "Purchase Request approval module" |
| `files` | paths with rough line counts |
| `evidence` | file:line and grep counts behind each claim |
| `current_shape` | how many modules, what their interfaces look like |
| `proposed_shape` | the one deep module and its interface (names only). Deepening moves existing behaviour behind the seam; a rule the code doesn't have yet (from a canvas or decision) goes in `risk` as a follow-up, not here |
| `dependency_category` | exactly one of `in-process` / `local-substitutable` / `ports-and-adapters` / `true-external` (see DEEPENING.md) |
| `strength` | `strong` / `worth-exploring` / `speculative` |
| `wins` | 3–6 bullets, at most 6 words each, in arch terms ("locality: bugs concentrate in one module"); never "easier to maintain" |
| `before_mermaid`, `after_mermaid` | `flowchart LR` blocks: the shallow cluster with leakage edges, then the deep module with what sits behind its seam |
| `risk` | what could go wrong, and how reversible it is |
| `effort` | S / M / L / XL |
| `bounded_context_conflict` | null, or the two contexts a canvas puts these modules in |
| `excluded_by` | null, or the rejected decision id it resembles (the walker should not return these, but flag rather than hide a near match) |

## Verifying the result

The walker's claims are often wrong in small ways that change the recommendation. Before presenting anything:

- **Read the cited lines** for each candidate's two or three load-bearing claims. A "pass-through" must forward unchanged; "nothing calls X" must survive a grep.
- **Check the dependency category** against DEEPENING.md and the code. An in-memory dict is `in-process`, not `local-substitutable`; a port needs two adapters in sight.
- **Context conflicts** count only when `research/ddd/` places the modules in different contexts. Clear any the walker inferred without a canvas.
- **Exclusions**: drop a candidate that matches a rejected decision (same modules, same move) and list it as "excluded: `<decision id>`". A candidate that only shares a module but proposes a different move stays, with the decision cited.
- Correct a field rather than drop the candidate, and say what you corrected.
