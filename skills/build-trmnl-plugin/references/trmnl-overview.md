# TRMNL Overview: What It Is and How Plugins Fit In

## The system model

TRMNL is an e-ink display device paired with a cloud service. The device itself does almost nothing: it wakes on a schedule, asks the TRMNL cloud "what image should I show right now," downloads a pre-rendered, pre-dithered bitmap, displays it, and goes back to sleep. **All rendering happens server-side** — Liquid template → HTML → dithered image — before the device ever sees it.

This is why building a plugin is, for most of the six approaches below, a *templating and data-shaping* problem, not a device-programming problem. You are writing Liquid + a small YAML config; TRMNL's cloud does the rest (rendering, dithering, delivery, refresh scheduling).

Refresh is device-polled on an interval, not push-driven — except that a webhook/plugin-merge update can make *new content available* before the next scheduled poll. TRMNL also skips regenerating a screen entirely if the underlying merge variables/poll response are unchanged since last time — so "freshness" to the end user really means "last time the data changed," not "last time it was polled."

## The six ways to build a plugin

Pick one deliberately — don't default to the same path for every request.

| Type | Hosting required | Data strategies | Pick when |
|---|---|---|---|
| **Private Plugin** | None (TRMNL-hosted) | polling, webhook, static, plugin-merge (combine other installed plugins) | **Default for personal use.** "Build me a plugin that shows X" almost always means this. |
| **Serverless** | None (runs in TRMNL's managed VM) | a `run(input)` function you author (Ruby/Node/PHP/Python) | You need real compute — signing requests, parsing non-JSON, multi-step API calls — but don't want to host a server. 128MB / 5s limits. Private beta as of these docs; don't migrate published plugins to it yet. |
| **Recipe** | None | same as Private Plugin | A Private Plugin the TRMNL team has approved for public marketplace listing. Same build process as Private Plugin — the difference is distribution. Updates auto-propagate to every install. |
| **Screenshot** | An existing external website | periodic screenshot capture of a URL | Displaying content that already exists as a web page (menus, schedules, dashboards, PDFs). No templating at all — out of scope for this skill. |
| **Third-Party / Public Plugin** | Your own web server | OAuth2 install flow + your server answers markup-generation pings | Maximum control, per-user settings, monetization. See [plugin-marketplace-lifecycle.md](plugin-marketplace-lifecycle.md). |
| **BYOS** (Bring Your Own Server) | Full server control | unrestricted | Bypassing the plugin system entirely — custom firmware/hardware projects. Out of scope for this skill. |

Private Plugin is the right default unless the user's description explicitly calls for server-side compute (→ Serverless) or a server-hosted, installable-by-others integration (→ Third-Party). If someone asks for Screenshot or BYOS, say plainly that this skill doesn't build those and point at `docs.trmnl.com/go` rather than forcing a Private Plugin shape onto a mismatched need.

## A syntax gotcha worth flagging every time

Variable interpolation is **not the same syntax in every file**:

- Inside `.liquid` template files: plain Liquid, `{{ variable }}`.
- Inside `settings.yml`'s `polling_url` / `polling_headers` / `polling_body`: **double-hash**, `##{{ variable }}` — e.g. `https://api.example.com/v1?api_key=##{{ api_key }}&user=##{{ trmnl.user.first_name }}`.
- Inside `.trmnlp.yml` (the *local dev config*, not `settings.yml`): yet another context, `{{ env.VARIABLE }}` for shell environment variable interpolation — see [trmnlp-cli.md](trmnlp-cli.md).

Mixing these up (single `{{ }}` in a polling URL, or `##{{ }}` inside a `.liquid` file) is the single most common structural mistake. Check it explicitly before treating a scaffold as done.

## Other mechanics worth knowing

- **`TRMNL_SKIP_DISPLAY`**: set `window.TRMNL_SKIP_DISPLAY = true` in markup (inside a conditional `<script>`), or return `"TRMNL_SKIP_DISPLAY": true` as a top-level key in a polling JSON response, to keep this plugin off the device's playlist rotation for this cycle. Best suited to private plugins to avoid showing stale/irrelevant content.
- **`TRMNL_SKIP_SCREEN_GENERATION`**: same mechanism, but skips the render/regenerate step specifically — use when you know there's nothing new to say and want to save a render cycle.
- **Device variability**: 800×480, 1-bit is the default TRMNL OG device assumption, but other supported device models (Kindle adapters, BYOS panels) have their own `width`/`height`/`color_depth`/`scale_factor`/`rotate`. This is *why* the Framework's size (`md:`/`lg:`) and bit-depth (`1bit:`/`2bit:`/`4bit:`) responsive variants exist — one template should degrade gracefully across this hardware diversity, not assume a single panel.
- **Test without credentials**: `https://trmnl.com/custom_plugin_example_data.json` is a public fixture endpoint good for a first polling test. Demo mode for any published plugin: `https://trmnl.com/plugins/<slug>?data=true` (add `&plugin_setting_id=xxx` to inspect one specific installed instance).
- **Plugin-merge strategy**: a private plugin can also read from *other plugins already installed on the same account* — e.g. `{{ weather_source.temperature }}` where `weather_source` is another plugin instance's keyname. Useful for composite dashboards without re-fetching the same data twice.
