---
name: build-trmnl-plugin
description: >-
  Scaffolds a new TRMNL e-ink display plugin end-to-end: selects the build path
  (Private Plugin, Serverless, or Third-Party/Marketplace), designs the
  settings.yml data strategy and 1-bit Liquid/Framework layout, checks the
  TRMNL marketplace for prior art, seeds a research artifact, and hands off once
  to qrspi. Use when designing or scaffolding a TRMNL plugin, recipe, or e-ink
  dashboard integration (e.g. "build a TRMNL plugin", "create a trmnl recipe",
  "scaffold a TRMNL webhook plugin"). Do not use for Screenshot/BYOS hardware
  projects or general web dashboards.
compatibility: Optional trmnlp CLI or Docker for local preview; internet access to query usetrmnl.com/recipes.json.
metadata:
  category: specialized
  arguments: "[plugin-description | ticket-id]"
---

# Build TRMNL Plugin

Scaffold a clean TRMNL plugin and seed a research doc for `qrspi`. TRMNL renders static, dithered 1-bit e-ink bitmaps server-side with no client interactivity—default to **Private Plugin** unless compute or marketplace distribution truly needs more.

```text
Pick build path (Private default) → Requirements → Marketplace prior art → Design gate
  → Scaffold templates → Seed research/*.md → Single handoff to qrspi
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **3 distinct syntaxes** | `{{ }}` = Liquid (`.liquid` files) · `##{{ }}` = polling fields (`settings.yml`) · `{{ env.VAR }}` = local shell env (`.trmnlp.yml`). Never mix them. |
| **Default Private Plugin** | Use Serverless (`run(input)`, 128 MB / 5 s) or Third-Party OAuth only when required. |
| **1-bit first, live data** | Design for pure black/white before `2bit:`/`4bit:` ([references/trmnl-framework-css.md](references/trmnl-framework-css.md)). Never default to `static` when a live source was requested. |
| **Never publish** | Never run `trmnlp login` or `trmnlp push`—local `serve` / `build` preview only. |
| **Out of scope** | Screenshot and BYOS plugins go to `docs.trmnl.com/go`; stop instead of forcing templates. |
| **Hand off once** | Seed `research/` and invoke `qrspi <TICKET>` once—do not run its loop here. |

## Workflow

### 1. Build path & requirements
- **Do**: Check git branch, `trmnl-plugins/`, and `which trmnlp`. Read [references/trmnl-overview.md](references/trmnl-overview.md) and confirm path (Private / Serverless / Third-Party), data strategy ([references/plugin-data-strategies.md](references/plugin-data-strategies.md)), priority layout (`full` / `half_horizontal` / `half_vertical` / `quadrant`), name, slug, and destination (`trmnl-plugins/<slug>/`).
- **Gate**: Ask for plugin idea, data source, and layout if empty.

### 2. Check marketplace prior art
- **Do**: Query `GET https://usetrmnl.com/recipes.json?search=<keywords>&sort-by=popularity` and report matching names, install/fork counts, and `custom_fields`.
- **Gate**: Proceed fresh, adapt a match's pattern, or stop if already solved.

### 3. Design gate & scaffold
- **Gate**: Draft `settings.yml`, Liquid/Framework components ([references/trmnl-liquid-filters.md](references/trmnl-liquid-filters.md), [references/trmnl-framework-css.md](references/trmnl-framework-css.md), or [references/plugin-marketplace-lifecycle.md](references/plugin-marketplace-lifecycle.md)), and explicitly verify `##{{ }}` vs `{{ }}` before writing.
- **Artifact**: Populate `templates/` (`settings.yml`, 4 layouts + `shared.liquid`, `.trmnlp.yml` with `{{ env.VAR }}`) or Third-Party route stubs. Offer `trmnlp serve` / `build` if installed.

### 4. Seed research doc & hand off
- **Artifact**: Invoke `write-artifact` (`template: research`) to save `research/{{date}}-trmnl-plugin-<slug>.md`. Ask whether to create (`linear`) or attach a ticket ID, invoke `qrspi <TICKET-ID>` once, and report paths.
