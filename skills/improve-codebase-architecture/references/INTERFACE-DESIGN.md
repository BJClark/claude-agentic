# Interface Design

When the user wants to explore alternative interfaces for a chosen deepening candidate, use this parallel subagent pattern. Based on "Design It Twice" (Ousterhout) — your first idea is unlikely to be the best.

Uses the vocabulary in [LANGUAGE.md](LANGUAGE.md) — **module**, **interface**, **seam**, **adapter**, **leverage**, **depth**.

## When to invoke

From SKILL.md Step 5 only, when the grill left at least two open questions about the interface shape (Deferred or New open questions that name the interface). SKILL.md asks the user first; if the grill closed the interface, the grilled sketch is the answer and this step doesn't run.

## Process

### 1. Frame the problem space

Before spawning subagents, write a user-facing explanation of the problem space for the chosen candidate:

- The constraints any new interface would need to satisfy (from the grill outcomes).
- The dependencies it would rely on, and which category they fall into (see [DEEPENING.md](DEEPENING.md)).
- A rough illustrative sketch (pseudocode or type stubs) to ground the constraints — not a proposal, just a way to make the constraints concrete.
- Any bounded-context or `research/ddd/` constraints that bind the interface.

Show this to the user, then immediately proceed to Step 2. The user reads and thinks while the subagents work in parallel.

### 2. Spawn subagents

Spawn 3 `architect` agents with model `sonnet` (4 when the dependency category is ports-and-adapters or true-external, per Agent 4 below), all in **one message** so they run in parallel. Pass `model: sonnet` on each call: the agent definition pins a different model. Each must produce a **radically different** interface for the deepened module. Tell each to write its design under the run's outputs (`thoughts/shared/<slug>-arch-alternative-<constraint>.md`) and return its ≤300-word summary.

Prompt each subagent with a separate technical brief (file paths, coupling details, dependency category from DEEPENING.md, what sits behind the seam). The brief is independent of the user-facing problem-space explanation in Step 1. Give each agent a different design constraint:

- **Agent 1** — *"Minimize the interface — aim for 1–3 entry points max. Maximise leverage per entry point. Callers may pay for flexibility by constructing richer inputs."*
- **Agent 2** — *"Maximise flexibility — support many use cases and extension. Accept that the interface is broader; justify every added entry point by a concrete caller."*
- **Agent 3** — *"Optimise for the most common caller — make the default case trivial. Advanced cases may require additional ceremony."*
- **Agent 4** (only when dependency category is 3 or 4) — *"Design around ports & adapters for the cross-seam dependency. Interface on our side of the port must be technology-agnostic."*

Each subagent's brief must include:
- The deep module's name, using the project glossary's prefLabels (`research/glossary/` schemes; concept ids for reference).
- The arch terms from `glossary/arch.yml` (prefLabel and one-line definition), and the words they replace.
- The relevant `DEEPENING.md` dependency category.
- The grill outcomes (Resolved / Deferred / New open questions) and any decision ids they cite, so the agent knows which constraints are firm and which are open.
- An instruction to use the glossary and arch vocabulary verbatim in the output.

Each subagent outputs:

1. **Interface** (types, methods, params — plus invariants, ordering, error modes).
2. **Usage example** showing how the most common caller uses it, in pseudocode.
3. **What the implementation hides behind the seam** — bullet list.
4. **Dependency strategy and adapters** (see [DEEPENING.md](DEEPENING.md)).
5. **Trade-offs** — where leverage is high, where it's thin, what callers pay for the choice.
6. **What it rejects** — the other constraints it deliberately deprioritized.

### 3. Present and compare

Present designs **sequentially** so the user can absorb each one, then compare them in prose. Contrast by:

- **Depth** — leverage at the interface. Which design asks callers to learn the least per unit of behaviour?
- **Locality** — where change concentrates. Which design keeps the most maintenance in one place?
- **Seam placement** — at the module edge vs. inside the implementation. Which design matches the dependency category?
- **Risk** — what's most likely to go wrong, including "interface feels right but the implementation is undefined."

After comparing, give your own **opinionated recommendation** — which design you think is strongest and why. If elements from different designs would combine well, propose a hybrid (name the elements explicitly; don't hand-wave).

### 4. Brief-then-Ask to pick

- **Brief**: summarize the three-way comparison in one paragraph and restate your recommendation with one-line rationale.
- `AskUserQuestion` options: one per design (`label` = short name, `description` = the key trade-off), plus `hybrid-<A>+<B>` if you proposed one, plus `none-want-more` (loops back to Step 2 with different constraints).

Record the chosen interface in the ticket body (references/TICKET.md). The ticket should include:
- The chosen interface (signature + invariants).
- Why it beat the alternatives (one line each, from your comparison).
- What the implementation hides (from the winning subagent's output).

## Discipline

- **Three genuinely different designs, not three flavours of one.** If two of your subagents return near-identical interfaces, re-prompt with sharper constraints.
- **Be opinionated at Step 3.** The user wants a strong read, not a menu. Recommend one.
- **Don't over-run this step.** Two rounds of "design it twice" means the problem isn't ready for a ticket — kick it to `/tech-spec`.
- **Ground every design in the arch scheme and the project glossary.** A design that uses "boundary," "service," or a domain name absent from the glossary is a rewrite, not a design; a genuinely new domain name goes to the drift rows for `/ubiquitous-language`.
