# Skill Research: build-trmnl-plugin

## Use Cases
1. "Build me a TRMNL plugin that shows today's weather from OpenWeatherMap" — polling strategy, needs an API key custom field, full + half-layout templates.
2. "Build a TRMNL plugin that displays whatever my home automation pushes via webhook" — webhook strategy, `merge_variables`/`merge_strategy` design, no polling config.
3. "Build a private plugin for my personal RSS reader, not for the marketplace" — polling strategy, private-only (skip the marketplace installation/OAuth flow entirely).
4. Anti-pattern to avoid: defaulting to `strategy: static` demo data when the user actually described a live data source — the skill must map the described need to polling/webhook explicitly, not fall back to static because it's simplest.

## Category
Workflow Automation (multi-step: gather requirements → check marketplace for prior art → scaffold trmnlp project → seed research → design gate → create/attach Linear ticket → hand off to `/qrspi`).

## Cadence
One-shot. The skill runs once per plugin to get it scaffolded, researched, and handed to qrspi. Further qrspi cycles (Research → Spec → Plan → Implement) are the user's own `/qrspi <ticket>` or `/loop /qrspi <ticket>` invocations — this skill does not manage that loop itself, per qrspi's own design.

## Requirements

- **Trigger**: `/build-trmnl-plugin [description or ENG-ticket]` — user describes a plugin idea in prose, or points at an existing Linear ticket that already describes one.
- **Input**: Free-text plugin description (data source, desired look) or a ticket ID/URL.
- **Output**:
  - Local trmnlp-compatible project scaffold: `.trmnlp.yml`, `src/settings.yml`, `src/full.liquid`, `src/half_horizontal.liquid`, `src/half_vertical.liquid`, `src/quadrant.liquid`, `src/shared.liquid` — default path `trmnl-plugins/<slug>/`, user-confirmable.
  - `research/YYYY-MM-DD-trmnl-plugin-<slug>.md` design doc (via `write-artifact`) capturing: chosen layout(s), data strategy + concrete field mapping (API/webhook payload → Liquid variables), TRMNL Design Framework components/classes chosen, `custom_fields` schema for `settings.yml`, and any marketplace prior-art found.
  - A Linear ticket (new via `linear` skill, or the one the user pointed at) referencing the design doc.
  - One `Skill(qrspi, <ticket-id>)` call to kick off the Q→R→S→P→I flow; qrspi's own Research/Spec role-skills (`research-codebase`, `tech-spec`) pick up the seeded `research/` doc automatically — no injection needed, purely file-based (confirmed via code investigation of `skills/qrspi/SKILL.md` and `skills/research-codebase/SKILL.md`).
- **Tools**: `Read, Grep, Glob, Write, Edit, Bash, Task/Agent, AskUserQuestion, TodoWrite, Skill` (Skill for `write-artifact`, `linear`, `qrspi`). `Bash` is optional-path only — check for a locally installed `trmnlp` gem (`which trmnlp`) to offer live preview (`trmnlp serve`); core scaffolding never depends on it, since the skill hand-writes files matching the format `trmnlp init` would generate.
- **Interactions** (AskUserQuestion gates):
  1. **Plugin type**: Private Plugin (default — no hosting), Serverless (needs real compute, no hosting), Third-Party/Public (needs the user's own server + OAuth, only if explicitly building for the marketplace). Screenshot/BYOS get a one-line "that's not what this skill builds, here's the doc" redirect rather than a full path. This gate exists precisely because the first research pass defaulted to "Private Plugin always" without surfacing the choice — now made explicit.
  2. Requirements (Private/Serverless path): data source & data strategy (polling/webhook/static/plugin-merge, or the `run(input)` contract for Serverless), target layout(s) (full/half_horizontal/half_vertical/quadrant/mashup), plugin name/slug.
  3. Marketplace prior-art review: if the recipes-search subagent finds close matches, ask whether to proceed fresh, fork/reference the found recipe's `custom_fields` pattern, or stop.
  4. Design gate: approve the drafted `settings.yml` + Liquid template plan before files are written for real (lightweight — not a full `/critique` pass). Called out here: verify `##{{ }}` vs `{{ }}` usage is correct before proceeding, since it's the most common structural mistake.
  5. Ticket/handoff gate: confirm ticket (new vs existing) before calling `Skill(qrspi, ...)`.

## Loop Design
N/A — Cadence is One-shot.

## Similar Skills
- **qrspi**: the build-flow engine this skill hands off to. No `context: fork` (uses `AskUserQuestion` at every destructive gate), `model: sonnet`, `Skill` in `allowed-tools`. Dispatches by live Linear ticket status; tracks state at `thoughts/shared/qrspi/<ticket>.md` with an anti-loop halt guard.
- **replatform-hanami**: closest structural analog — a domain-specific orchestrator that does one-time setup (writes `research/` characterization + mapping docs) then calls `Skill(qrspi, ...)` per turn. Directory shape: one `SKILL.md` + `references/` only, no `templates/`, no `agents/`. `build-trmnl-plugin` differs in cadence (one qrspi call, not a recurring per-turn loop) but borrows the exact seed-then-handoff pattern.
- **improve-issue**: the skill qrspi calls when a ticket is in Backlog/Todo — establishes the acceptance-criteria bar that a plugin ticket should already meet by the time `build-trmnl-plugin` hands it off.
- **write-artifact**: used to persist the design doc with auto-injected frontmatter instead of hand-rolling it.

## Conventions to Follow
- Frontmatter: `model: sonnet`, no `context: fork` (this skill uses `AskUserQuestion` throughout), `argument-hint: [plugin description or ENG-ticket]`.
- `allowed-tools`: minimal set above — no destructive Bash beyond an optional `which trmnlp` / `trmnlp serve` for preview.
- Directory shape: `SKILL.md` + `references/` (TRMNL domain knowledge, loaded on demand) + `templates/` (scaffold starter files, since this skill — unlike replatform-hanami — produces a concrete generated-code artifact, not just markdown).
- Seed `research/` *before* the `Skill(qrspi, ...)` call, exactly like replatform-hanami's Phase 0, so qrspi's Research/Spec steps find it automatically.

## Domain Knowledge Gathered (TRMNL Framework, via Context7: `/websites/usetrmnl_framework`, `/websites/usetrmnl_go`, `/usetrmnl/trmnl-liquid`, `/usetrmnl/trmnlp`)

**Design framework / layouts**
- Base structure: `<div class="screen"><div class="view view--full"><div class="layout">...</div></div></div>`.
- View sizes map 1:1 to the four markup keys a plugin server must return: `view--full`, `view--half_horizontal`, `view--half_vertical`, `view--quadrant`.
- `layout--row` / `layout--col` (flexbox), alignment modifiers (`layout--center`, `layout--left/right/top/bottom`, `layout--stretch[-x|-y]`).
- Components: `title_bar`, `value` (with `value--small/large/xlarge/xxlarge/xxxlarge`, `value--tnums` for tabular numerals), `label` (`label--outline/underline/gray/inverted`, `label--small`), `item` (`item--emphasis-1/2/3`), `richtext`, `table`/`table--large`, `divider` (auto-detects background via `bg--*`), `mashup` layouts for combining multiple plugins (`mashup--2x2`, `mashup--1Lx2R`, `mashup--2Lx1R`, `mashup--1Tx1B`, `mashup--1Tx2B`, `mashup--2Tx1B`, etc.).
- Responsive prefixes compose: size (`md:`, `lg:`), orientation (`portrait:`), and **bit-depth** (`1bit:`, `2bit:`, `4bit:`) — e.g. `md:portrait:4bit:flex--col`. Bit-depth targeting exists specifically because e-ink panels vary in grayscale capability.
- `image-dither` class applies Floyd-Steinberg-style dithering for grayscale illusion on 1-bit displays; `bg--{shade}` offers 16 gray levels via dither patterns, not true grayscale.
- Screen scale variants (`screen--scale-xsmall` etc.) for density control.

**Data strategies (`src/settings.yml`)**
- `strategy: polling | webhook | static`.
- Polling: `polling_verb` (get/post), `polling_url` (single or multi-line for multiple endpoints), `polling_headers` (`&`-delimited `key=value`), `polling_body` for POST. Multiple URLs are namespaced in templates as `IDX_0`, `IDX_1`, ... ; a single URL is unnamespaced.
- Webhook (private plugins only): `POST /api/custom_plugins/{plugin_uuid}` with body `{"merge_variables": {...}, "merge_strategy": "replace|deep_merge|stream", "stream_limit": N}`. `deep_merge` for nested-object updates, `stream` for append-only arrays (e.g. time-series logging) with a `stream_limit` cap. `GET` on the same endpoint reads current `merge_variables`.
- Static: `static_data:` literal JSON block — for demos/fixtures only, not a substitute for a real live source.
- Plugin metadata always available to templates: `trmnl.user` (name, locale, time_zone, time_zone_iana, utc_offset), `trmnl.device` (friendly_id, percent_charged, wifi_strength, height, width), `trmnl.system.timestamp_utc`, `trmnl.plugin_settings.instance_name`.
- `no_screen_padding` and `dark_mode` are per-plugin yes/no settings.

**Liquid templating (`trmnl-liquid` gem)**
- `{% template name %}...{% endtemplate %}` + `{% render "name", var: val %}` for reusable chunks — use for repeated card/row markup instead of copy-pasting.
- Notable custom filters: `number_with_delimiter`, `number_to_currency` (locale-aware), `pluralize` (Rails-inflection-aware), `l_date` / `l_word` (I18n localization, needs `trmnl-i18n`/`rails-i18n` gems), `days_ago`, `ordinalize` (adds `<<ordinal_day>>` suffix), `qr_code` (SVG, module size + error-correction level `l/m/q/h`), `markdown_to_html`, `parse_json`, `json`, `where_exp` / `find_by` / `group_by` / `sample` / `map_to_i` (collection ops), `append_random` (unique DOM ids for chart containers).

**Local dev (`trmnlp` CLI/gem)**
- `trmnlp init <name>` scaffolds exactly the file set above; `trmnlp serve` runs a live-reload preview server (`/full`, `/half_horizontal`, `/half_vertical`, `/quadrant`, `/data`, `/poll`, `/render/full.png` with real e-ink dithering applied); `trmnlp login` / `trmnlp push` / `trmnlp pull` / `trmnlp clone <name> <id>` sync with usetrmnl.com; `trmnlp build` emits static HTML. `.trmnlp.yml` holds dev-only config: `watch` paths, `custom_fields` (supports `{{ env.VAR }}` interpolation — critical for not committing API keys), `time_zone`, `variables` overrides, `custom_filters`.

**Public plugin lifecycle (marketplace-intended plugins only)**
- `POST /plugins/my/new` registers a plugin with 5 required URLs: Installation URL, Installation Success Webhook URL, Plugin Management URL, **Plugin Markup URL** (TRMNL polls this to generate screens), Uninstallation Webhook URL.
- Install flow: OAuth-style — TRMNL redirects with a `code`, plugin server exchanges it at `POST /oauth/token` for an `access_token`, TRMNL then POSTs user info to the Installation Success Webhook.
- Screen generation: TRMNL `POST`s to the Plugin Markup URL with `user_uuid` and a `trmnl` metadata object; the plugin server must respond with `{"markup", "markup_half_horizontal", "markup_half_vertical", "markup_quadrant", "shared"}` — **all four required for marketplace publication**.
- Uninstall: TRMNL POSTs `{"user_uuid"}` to the Uninstallation Webhook for teardown.
- This entire OAuth/webhook lifecycle is irrelevant for **private plugins** (the common case for personal builds) — those only need the webhook/polling `settings.yml` config and no server-hosted install/markup endpoints at all. The skill must branch on private-vs-marketplace early since it changes the whole scope of what gets built.

**Constraints to encode**
- Standard resolution 800×480; e-ink displays render 1-bit (pure B/W) by default, with 2-bit/4-bit grayscale support on newer panels — hence the bit-depth-aware CSS variants and dithering utilities. Templates should be built against 1-bit assumptions first, then layer `2bit:`/`4bit:` refinements.
- Refresh is device-polled on an interval (`refresh_interval` in minutes), not push-driven except via the webhook merge-variable mechanism — plugins should treat data as "the freshest thing available at last refresh," not real-time.

## Conceptual Background (added per user feedback — "more background on how these things work")

The user flagged that the first pass over-indexed on API mechanics and under-explained the *system* — what TRMNL is, and how the six plugin-building approaches relate. Gathered via `help.trmnl.com` (compare-custom-plugin-types, private-plugins, serverless articles) and `docs.trmnl.com/go` (the canonical docs, `docs.usetrmnl.com` 301-redirects here).

**What TRMNL is**: an e-ink display device + cloud service. The device does almost nothing locally — it wakes on a schedule, asks the TRMNL cloud "what image should I show," downloads a pre-rendered, pre-dithered bitmap, displays it, and sleeps. All rendering (Liquid → HTML → dithered image) happens server-side. This is *why* the plugin-authoring surface is a templating problem, not a device-programming problem, for 5 of the 6 approaches below.

**The six ways to build a plugin — pick one deliberately, don't default to the same one every time**:

| Type | Hosting required | Data strategies | Pick when |
|---|---|---|---|
| **Private Plugin** | None (TRMNL-hosted) | polling, webhook, static, plugin-merge (combine other installed plugins' data) | Default choice for personal use — the case this skill should optimize for |
| **Serverless** | None (runs in TRMNL's managed VM) | a `run(input)` function you write (Ruby/Node/PHP/Python) | You need real compute (auth signing, non-JSON parsing, multi-step API calls) but don't want to run your own server. 128MB / 5s limits. Currently private beta. |
| **Recipe** | None | same as Private Plugin | A Private Plugin that TRMNL has approved for public listing — same build, different distribution; updates auto-propagate to installs |
| **Screenshot** | An existing external website | periodic screenshot capture | Displaying content that already exists as a web page (menus, schedules, dashboards) — no templating at all |
| **Third-Party / Public Plugin** | Your own web server | OAuth2 install flow + your server responds to markup-generation pings | Maximum control, per-user settings, monetization — the flow documented in the Plugin Marketplace section (installation/OAuth/markup/uninstall webhooks) |
| **BYOS** (Bring Your Own Server) | Full server control | unrestricted | Bypassing the plugin system entirely, e.g. custom firmware/hardware projects |

This reframes the skill's default: **most invocations should build a Private Plugin** (zero hosting, matches "build me a plugin that shows X" asks) and only branch to Serverless (needs real compute) or Third-Party (needs the marketplace/OAuth flow, explicit "for the marketplace" ask) when the user's description calls for it. Screenshot and BYOS are edge cases worth a one-line mention in the requirements-gathering step, not full workflow support.

**Correction to the original scaffold assumption**: the *primary* way to build a Private Plugin is TRMNL's in-browser WYSIWYG/Liquid editor, not the `trmnlp` CLI — `trmnlp` (the community/official local-dev gem) exists to let you edit the same plugin's files locally with live reload and `push`/`pull` them to that same server-side plugin record. The skill should still scaffold local `trmnlp`-shaped files (better for Claude-driven iteration and version control than describing browser clicks), but the SKILL.md and references must be clear that `trmnlp push` is how those files actually reach TRMNL — there's no "deploy your own server" step for a Private Plugin.

**Important syntax gotcha to encode**: variable interpolation inside `settings.yml`'s `polling_url`/`polling_headers`/`polling_body` uses **`##{{ variable }}`** (double-hash), not the `{{ variable }}` used inside `.liquid` template files. Getting this wrong (using single `{{ }}` in polling config, or `##{{ }}` inside a Liquid template) is a real, easy-to-make mistake worth calling out explicitly in the SKILL.md guidelines and the settings.yml template comments.

**Other mechanics worth encoding as references, not just trivia**:
- `TRMNL_SKIP_DISPLAY` / `TRMNL_SKIP_SCREEN_GENERATION` — a plugin can set these (in markup via `<script>` or as a top-level polling-response key) to skip being shown on a playlist or skip regenerating a screen when there's nothing new to say. Relevant for polling sources that don't update often.
- TRMNL skips regenerating a screen entirely if merge variables are unchanged between polls/webhooks — so "freshness" for the user is really "last time the underlying data changed," not last poll time.
- Device variability: the 800×480/1-bit assumption is the default TRMNL OG device; other supported device models (Kindle adapters, BYOS panels) have their own width/height/color_depth/scale_factor/rotate — the framework's size and bit-depth responsive variants exist specifically to let one template degrade gracefully across this hardware diversity.
- Public test endpoint `https://trmnl.com/custom_plugin_example_data.json` and demo-mode URLs (`https://trmnl.com/plugins/<slug>?data=true`) are useful for a design/testing step without needing real credentials yet.
