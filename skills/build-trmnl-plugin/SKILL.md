---
name: build-trmnl-plugin
description: "Scaffold a new TRMNL e-ink display plugin end-to-end: choose the right build path (Private Plugin, Serverless, or Third-Party/Marketplace), design the settings.yml data strategy and Liquid/Framework layout, check the marketplace for prior art, seed a research artifact, then hand off to /qrspi for the Q→R→S→P→I implementation. Use when the user wants to build, scaffold, or design a new TRMNL plugin, recipe, or e-ink dashboard integration. Triggers on 'build a TRMNL plugin', 'make a TRMNL plugin for X', 'create a trmnl recipe', 'scaffold a trmnl plugin', 'TRMNL plugin for my e-ink display'."
model: sonnet
allowed-tools: Read, Grep, Glob, Write, Edit, Bash(which trmnlp), Bash(which docker), Bash(trmnlp serve*), Bash(trmnlp build*), Bash(mkdir *), Task, AskUserQuestion, Skill, TodoWrite
argument-hint: [plugin description or ENG-ticket]
---

# Build TRMNL Plugin

Ultrathink about what makes TRMNL plugin work different from ordinary web development: nearly everything renders server-side onto a device that only displays a static, dithered bitmap it was handed — there's no client-side interactivity to fall back on, no color to lean on, and three different `{{ }}`-shaped interpolation syntaxes that look interchangeable but aren't (Liquid in `.liquid` files, `##{{ }}` in `settings.yml`, `{{ env.X }}` in `.trmnlp.yml`). Most requests want the simplest path — a Private Plugin, zero hosting — so don't reach for the marketplace/OAuth machinery unless the user actually asked to distribute this to other people. Your job is to turn a plugin idea into a scaffolded project plus a design doc that `/qrspi` can pick up and drive to completion — not to build the plugin yourself end-to-end in this one invocation.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current`
- **Existing TRMNL plugin scaffolds**: !`ls trmnl-plugins/ 2>/dev/null || echo "(none)"`
- **`trmnlp` installed locally**: !`which trmnlp 2>/dev/null || echo "(not found — local preview will use docker or be skipped)"`

## Initial Response

- **If `$ARGUMENTS` looks like a ticket ID** (e.g. `ENG-123`) and that ticket already describes a plugin: read it, treat its description as the plugin idea, and skip straight to Step 1 with that context loaded.
- **If `$ARGUMENTS` is a free-text plugin description**: begin Step 1 immediately.
- **If `$ARGUMENTS` is empty**: ask for a one- or two-sentence plugin idea (data source + what it should show), e.g. "today's weather from OpenWeatherMap" or "whatever my home automation pushes via webhook." Then begin Step 1.

## Process Steps

### 1. Choose the Build Path

Read [references/trmnl-overview.md](references/trmnl-overview.md) if you haven't already this session — it has the full decision table. Ask via `AskUserQuestion`:

- **Private Plugin** (recommended default) — no hosting, TRMNL-hosted rendering. Right for the large majority of "build me a plugin that shows X" requests, including ones the user eventually wants to submit as a public **Recipe** later (same build, different distribution step).
- **Serverless** — no hosting, but needs a `run(input)` function (Ruby/Node/PHP/Python) for real compute (auth signing, non-JSON parsing, multi-step calls). Private beta; 128MB/5s limits.
- **Third-Party / Public Plugin** — the user's own server, OAuth install flow, full control, marketplace-distributable. Only pick this if the user explicitly wants other people to install this plugin and is willing to host something.

If the description clearly wants a **Screenshot** plugin (displaying an existing webpage) or **BYOS** (custom hardware/firmware), say plainly this skill doesn't build those, point at `docs.trmnl.com/go`, and stop rather than forcing a mismatched shape.

### 2. Gather Plugin Requirements

Ask via `AskUserQuestion`, tailored to the chosen path:

- **Data strategy**: polling / webhook / static / plugin-merge (Private Plugin), or the `run(input)` language + external calls it needs to make (Serverless). Default away from `static` unless the user genuinely wants fixture data — see [references/plugin-data-strategies.md](references/plugin-data-strategies.md).
- **Layout target(s)**: which of full / half_horizontal / half_vertical / quadrant matter most (all four are still scaffolded — this is about where design effort concentrates).
- **Plugin name and slug** (kebab-case slug becomes the scaffold directory name).

Confirm the scaffold destination: default `trmnl-plugins/<slug>/`, or a path the user specifies.

### 3. Check the Marketplace for Prior Art

Spawn a research subagent (`Task`) to query the public Recipes API — no auth needed — for existing plugins close to this idea:

```
GET https://usetrmnl.com/recipes.json?search=<keywords>&sort-by=popularity
```

Ask it to report: matching recipe names, install/fork counts, and each match's `custom_fields` shape (useful prior art for field design even when not reusing anything directly). Present findings via `AskUserQuestion`:
- Proceed fresh (no close match, or existing ones don't fit)
- Reuse a found recipe's `custom_fields`/layout pattern as a starting point
- Stop (an existing recipe already does this — point the user at it instead of building a duplicate)

### 4. Draft and Approve the Design

Using [references/trmnl-framework-css.md](references/trmnl-framework-css.md), [references/trmnl-liquid-filters.md](references/trmnl-liquid-filters.md), and [references/plugin-data-strategies.md](references/plugin-data-strategies.md) (or [references/plugin-marketplace-lifecycle.md](references/plugin-marketplace-lifecycle.md) for the Third-Party path), draft:

- The `settings.yml` plan: strategy, refresh_interval, custom_fields.
- The Liquid/Framework plan: which components (`value`, `label`, `item`, `richtext`, `table`, `mashup`...) and layout classes per view, and the data-field-to-markup mapping.
- **Explicitly verify interpolation syntax before presenting**: `##{{ }}` only in `settings.yml` polling fields, plain `{{ }}` only in `.liquid` files. This is the most common structural mistake — check it here, not after files are written.

Present the plan concisely and get approval via `AskUserQuestion` (approve / tweak / redo). This is a lightweight gate, not a full `/critique` pass — the goal is catching a wrong data-shape assumption before scaffolding, not exhaustive design review.

### 5. Scaffold the Project

Write the approved design into the confirmed destination, using [templates/](templates/) as starting shapes (fill in every `__UPPERCASE__` token; leave real `{{ }}`/`##{{ }}`/`{% %}` syntax untouched):

- `settings.yml` (from `templates/settings.yml.template`)
- `full.liquid`, `half_horizontal.liquid`, `half_vertical.liquid`, `quadrant.liquid`, `shared.liquid`
- `.trmnlp.yml` (from `templates/trmnlp.yml.template`) — local dev config only, put secrets behind `{{ env.VAR }}`, never inline

For the Third-Party path, scaffold the equivalent server-side route stubs (install redirect, OAuth token exchange, markup endpoint, uninstall webhook) described in [references/plugin-marketplace-lifecycle.md](references/plugin-marketplace-lifecycle.md) instead of the `trmnlp` file set.

If `trmnlp` (or `docker`) is available per Current Context, offer to run `trmnlp serve` or `trmnlp build` for a local preview — never `trmnlp login` or `trmnlp push` (not in this skill's tool grant; those are the user's own account actions to take when ready).

### 6. Seed the Research Artifact

Call `Skill(write-artifact, ...)` with `template: research` to persist the design as `research/{{date}}-trmnl-plugin-<slug>.md`, capturing: build path chosen, data strategy + field mapping, layout/component choices, `custom_fields` schema, and any marketplace prior-art findings from Step 3. This is what `qrspi`'s Research/Spec role-skills will pick up automatically — no other integration needed, it's purely file-based.

### 7. Ticket and Handoff to `/qrspi`

Ask via `AskUserQuestion`: create a new Linear ticket for this build via `Skill(linear, ...)`, or use an existing ticket ID the user already pointed at. Once a ticket ID is settled, call `Skill(qrspi, "<TICKET-ID>")` once.

Report back: scaffold path, research doc path, ticket link, and what happens next — further `qrspi` cycles are the user's own `/qrspi <ticket>` or `/loop /qrspi <ticket>` calls; this skill's job ends after the first handoff.

## Guidelines

1. **Default to Private Plugin.** Only branch to Serverless or Third-Party when the description or the user's answer to Step 1 calls for it — don't let marketplace/OAuth complexity leak into a personal-use build.
2. **The three interpolation syntaxes are not interchangeable.** `{{ }}` (Liquid, in `.liquid` files), `##{{ }}` (`settings.yml` polling fields), `{{ env.X }}` (`.trmnlp.yml`, shell env only). Get this right in every file you write, and call it out explicitly at the Step 4 design gate.
3. **`static` strategy is a fixture, not a shortcut.** Don't default to it because it's the easiest strategy to scaffold when the user described a live data source.
4. **Never run `trmnlp login` or `trmnlp push`.** Those publish to the user's real account; they're deliberately outside this skill's tool grant. Local preview (`serve`/`build`) is fine; publishing is the user's call.
5. **Build for 1-bit first.** Every layout decision should hold up on a pure black/white render before layering `2bit:`/`4bit:` refinements — see [references/trmnl-framework-css.md](references/trmnl-framework-css.md).
6. **Screenshot and BYOS are out of scope.** Say so plainly and point at the docs rather than forcing either into this skill's Private/Serverless/Third-Party shape.
7. **This skill hands off once, then stops.** It is not a loop — seeding `research/` and making one `Skill(qrspi, ...)` call is the full extent of its job; don't try to manage qrspi's own per-stage cycling from inside here.
