# Plugin Data Strategies: settings.yml, Webhooks, Serverless

## Contents

- `settings.yml` — canonical schema
- Webhook strategy
- Static strategy
- Plugin-merge
- Skipping display / regeneration
- Serverless — the `run(input)` contract

Applies to the **Private Plugin** and **Recipe** paths (Serverless has its own contract, covered at the bottom). See [trmnl-overview.md](trmnl-overview.md) for which path to pick.

## `settings.yml` — canonical schema

```yaml
---
# required:
name: My Awesome Plugin
strategy: polling         # polling | webhook | static

# generic options:
refresh_interval: 60      # minutes; must be one of: 15 | 60 | 360 | 720 | 1440
no_screen_padding: 'no'   # 'no' | 'yes' — quotes are required, this is a YAML gotcha
dark_mode: 'no'           # 'no' | 'yes' — quotes are required

# polling strategy only:
polling_verb: GET               # GET | POST
polling_url: https://example.com/api?key=##{{ api_key }}
polling_headers: 'Authorization=Bearer ##{{ token }}&Accept=application/json'  # & delimited, = separated
polling_body: '{"station": "##{{ station }}"}'   # used when polling_verb is POST

# static strategy only:
static_data: '{"foo": "bar"}'   # JSON string literal

# custom plugin form fields (optional — the settings UI a user sees when installing):
custom_fields:
  - keyname: units
    name: Units
    field_type: select
    options:
      - Metric
      - Imperial
    default: Imperial
    help_text: Choose your preferred measurement system
```

Field notes:
- `strategy` is the single most important field — it determines which other keys apply. Don't mix polling and webhook keys in the same file.
- `refresh_interval` is an **enum**, not a free integer — using an unlisted value is invalid.
- `no_screen_padding` / `dark_mode` must be quoted `'yes'`/`'no'` strings — unquoted YAML booleans (`yes`/`no` parse as `true`/`false` in YAML 1.1) will misbehave.
- `custom_fields[].field_type` commonly includes `string`, `select` (needs `options`), `author_bio` (a special descriptive/marketing field type, not user input). Each entry needs a unique `keyname` — that's the identifier used to read the value back in templates/interpolation.

### Variable interpolation inside `settings.yml`

Use **`##{{ }}`** (double-hash), not plain Liquid `{{ }}` — this only applies to `polling_url`/`polling_headers`/`polling_body`, not to `.liquid` template files (see the gotcha section in [trmnl-overview.md](trmnl-overview.md)). Both custom field keynames (`##{{ api_key }}`) and global metadata (`##{{ trmnl.user.first_name }}`) are addressable this way.

### Multiple polling URLs

`polling_url` can list more than one URL (one per line). Multi-URL responses are namespaced in templates as `IDX_0`, `IDX_1`, ... in request order; a single URL's response is *not* namespaced (fields are top-level):

```liquid
{{ IDX_0.temperature }}
{{ IDX_1.forecast[0].high }}
```

## Webhook strategy

For `strategy: webhook`, TRMNL exposes a per-plugin endpoint at `https://usetrmnl.com/api/custom_plugins/{plugin_uuid}`:

- **`POST`** — sets/updates content. Body: `{"merge_variables": {...}, "merge_strategy": "replace|deep_merge|stream", "stream_limit": N}`.
  - `merge_strategy` defaults to `replace` if omitted.
  - `deep_merge` — combine new keys into existing nested objects instead of overwriting the whole payload. Use when only part of a nested structure changes per update.
  - `stream` — append incoming values to top-level arrays (e.g. logging a time series); `stream_limit` caps array length by dropping the oldest entries.
  - Payload is capped at roughly 2KB — this is not a bulk-data channel.
- **`GET`** — reads back the currently-stored `merge_variables` (useful for debugging what's actually reaching the template).

No server hosting is required to *receive* this — the caller (your own script, Apple Shortcuts, Google Sheets, Cloudflare Workers, a GitHub Action, home automation, etc.) just needs to be able to make an outbound HTTPS POST. This is the strategy to reach for when the *source* of data can push, rather than needing to be polled.

## Static strategy

`static_data` is a literal JSON blob baked into `settings.yml`. Legitimate for fixtures/demos while iterating on layout — **not** a substitute for a real live source when the user described one. Don't let "static" become the default just because it's the simplest strategy to scaffold.

## Plugin-merge

A private plugin's templates can also reference data from other plugin instances already installed on the same account, by that plugin's keyname — e.g. `{{ weather_source.temperature }}`. No `settings.yml` strategy field covers this; it's a template-level capability layered on top of whichever strategy the *source* plugin uses.

## Skipping display / regeneration

- Markup-level: wrap `<script>window.TRMNL_SKIP_DISPLAY = true;</script>` in a conditional.
- Polling-response-level: return a top-level `"TRMNL_SKIP_DISPLAY": true` key in the JSON your polling endpoint returns.
- `TRMNL_SKIP_SCREEN_GENERATION` (same two placements) skips the render step itself rather than just hiding from rotation — use when you positively know there's nothing new.

## Serverless — the `run(input)` contract

An alternative to polling when you need real compute (signing requests, non-JSON parsing, multi-step calls) but don't want to host anything. Currently private beta.

```ruby
def run(input)
  { input:, quotes: }
end
```
```javascript
async function run(input) {
  const res = await fetch("https://dummyjson.com/quotes?limit=1");
  const data = await res.json();
  return { quote: data.quotes[0] };
}
```
```python
def run(input):
    return {"quote": data["quotes"][0]}
```
```php
function run($input) {
  $ch = curl_init("https://dummyjson.com/quotes?limit=1");
  curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
  $data = json_decode(curl_exec($ch), true);
  return ["quote" => $data["quotes"][0]];
}
```

- `input` contains global variables (the `trmnl` metadata object) plus any configured custom form field values.
- Must return a JSON-serializable hash/dict — that becomes the template's data context, same as a polling response would.
- **Constraints**: 128MB memory, 5 second timeout, network access included. Additional package installation requires a manual support request — don't assume arbitrary dependencies are available.
- Ruby has `httparty` preinstalled, Node has built-in `fetch`, PHP has curl, Python has `Requests` — reach for those before assuming a package needs installing.
- A webhook-strategy private plugin bypasses the Serverless function entirely — the two are distinct execution paths, don't mix them in one plugin's design.
