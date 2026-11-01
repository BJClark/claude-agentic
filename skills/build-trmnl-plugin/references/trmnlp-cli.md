# Local Development with `trmnlp`

`trmnlp` (`gem install trmnl_preview`, or `docker pull trmnl/trmnlp`) is the community/official local-dev tool for editing a Private Plugin's files with live reload instead of the in-browser editor, then syncing them to the real server-side plugin record via `push`/`pull`. **It is not a separate deployment target** — a Private Plugin is still hosted entirely by TRMNL; `trmnlp` just gives you a nicer local editing loop for the same plugin.

## Project structure

```
my_plugin/
├── .trmnlp.yml           # local dev server config (never uploaded)
└── src/
    ├── full.liquid
    ├── half_horizontal.liquid
    ├── half_vertical.liquid
    ├── quadrant.liquid
    ├── shared.liquid
    └── settings.yml
```

This is the exact shape this skill scaffolds (see `templates/`). Note: the *server-side* export of a plugin (via "download ZIP") contains only `settings.yml` + the four `.liquid` view files — `shared.liquid` and `.trmnlp.yml` are local-dev-only constructs (shared markup gets folded server-side into the plugin record, not shipped as a separate synced file).

## Commands

```bash
trmnlp init my_plugin          # scaffold a new project (--skip_liquid for a bare one)
cd my_plugin
trmnlp serve                   # live-reload preview server, default 127.0.0.1:4567
trmnlp login                   # authenticate — interactive, or export TRMNL_API_KEY=user_...
trmnlp push                    # upload: creates a new plugin first time, updates thereafter
trmnlp pull [--force]          # download latest from server, overwriting local files
trmnlp clone my_plugin 123     # first-time download of an existing plugin by ID
trmnlp build                   # emit static HTML for all four views
trmnlp version
```

**This skill never runs `trmnlp login` or `trmnlp push` on the user's behalf** — those authenticate as and publish to the user's real TRMNL account. Scaffold the files, optionally offer `trmnlp serve`/`trmnlp build` for local preview if the gem is already installed, and tell the user to run `login`/`push` themselves when they're ready.

## `trmnlp serve` routes

- `/full`, `/half_horizontal`, `/half_vertical`, `/quadrant` — HTML preview per view
- `/data` — current JSON data context
- `/poll` — manually trigger a polling-strategy fetch
- `/render/full.html` — raw HTML
- `/render/full.png` — PNG **with real e-ink Floyd-Steinberg dithering applied** — the closest local approximation to how it'll actually look on-device

## `.trmnlp.yml` — local dev config

```yaml
---
watch:                 # auto-reload on changes to these paths (`watch: false` disables)
  - src
  - .trmnlp.yml

custom_fields:          # values for settings.yml's custom_fields, dev-only
  station: "{{ env.ICAO }}"          # interpolates $ICAO from the shell — keeps secrets out of git
  api_key: "{{ env.WEATHER_API_KEY }}"

time_zone: America/New_York   # IANA identifier, injected into trmnl.user for local testing

variables:              # override any trmnl.* value for local testing
  trmnl:
    user:
      name: Peter Quill
    plugin_settings:
      instance_name: Weather Dashboard

custom_filters:          # advanced: register your own Liquid filters
  MyFilters: lib/my_filters.rb
```

Note the interpolation syntax here — `{{ env.VARIABLE }}` — is a **third, distinct** context from Liquid's `{{ }}` and `settings.yml`'s `##{{ }}`. See the gotcha section in [trmnl-overview.md](trmnl-overview.md); don't let these three bleed into each other.

## Docker alternative

```bash
docker run --publish 4567:4567 --volume "$(pwd):/plugin" trmnl/trmnlp serve
docker run --volume "$(pwd):/plugin" trmnl/trmnlp init my_plugin
docker run --volume "$(pwd):/plugin" trmnl/trmnlp build
docker run --volume "$(pwd):/plugin" trmnl/trmnlp push
```

Useful when the user doesn't want the Ruby gem installed locally — offer this as the preview option if `which trmnlp` comes up empty but `docker` is available.
