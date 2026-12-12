# Language

Shared vocabulary for every suggestion this skill makes. Use these terms exactly — don't substitute "component," "service," "API," or "boundary." Consistent language is the whole point.

## Terms

The terms live in `glossary/arch.yml` (in this skill's folder), a SKOS-style scheme checked by Gate 1 like any project glossary: **Module**, **Interface**, **Implementation**, **Depth** (deep / shallow), **Seam**, **Adapter**, **Leverage**, **Locality**. Each concept's `hiddenLabel` list holds the words to avoid (component, service, API, signature, boundary, unit). Read the file once per run; the definitions there are the ones to use.

## Principles

- **Depth is a property of the interface, not the implementation.** A deep module can be internally composed of small, mockable, swappable parts — they just aren't part of the interface. A module can have **internal seams** (private to its implementation, used by its own tests) as well as the **external seam** at its interface.
- **The deletion test.** Imagine deleting the module. If complexity vanishes, the module wasn't hiding anything (it was a pass-through). If complexity reappears across N callers, the module was earning its keep. The former is a deepening candidate; the latter is a keeper.
- **The interface is the test surface.** Callers and tests cross the same seam. If you want to test *past* the interface, the module is probably the wrong shape.
- **One adapter means a hypothetical seam. Two adapters means a real one.** Don't introduce a seam unless something actually varies across it. In this repo, "production adapter + test adapter" is the usual second instance that justifies a port.

## Relationships

- A **Module** has exactly one **Interface** (the surface it presents to callers and tests).
- **Depth** is a property of a **Module**, measured against its **Interface**.
- A **Seam** is where a **Module**'s **Interface** lives.
- An **Adapter** sits at a **Seam** and satisfies the **Interface**.
- **Depth** produces **Leverage** for callers and **Locality** for maintainers.

## Relationship to other vocabularies in this repo

- **DDD bounded context** (`research/ddd/`) and **Seam** are different concepts. A bounded context groups modules by *domain meaning*; a seam is a *technical interface location*. Candidates that want to merge modules from two bounded contexts need explicit user confirmation.
- **The project glossary** (`research/glossary/` schemes, owned by `/ubiquitous-language`) names the *domain* vocabulary. The `arch` scheme names the *architecture* vocabulary. Both appear in every suggestion: the domain name goes on the module ("the Purchase Request approval module"), the architecture term describes its shape ("deep", "behind one seam"). The `arch` scheme ships with this skill and is never copied into a project's glossary.

## Rejected framings

- **Depth as ratio of implementation-lines to interface-lines** (Ousterhout): rewards padding the implementation. We use depth-as-leverage instead.
- **"Interface" as the TypeScript `interface` keyword or a class's public methods**: too narrow — interface here includes every fact a caller must know.
- **"Boundary"**: overloaded with DDD's bounded context. Say **seam** or **interface**.
- **"Refactor" as the headline**: refactoring is a mechanism; the outcome we track is *deepening*. Naming the mechanism hides whether it improved leverage or just moved code around.
