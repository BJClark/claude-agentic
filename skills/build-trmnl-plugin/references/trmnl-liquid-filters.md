# TRMNL Liquid: Custom Filters, Tags, and Reuse Patterns

TRMNL templates run on standard Liquid plus a custom filter/tag set (`trmnl-liquid` gem) purpose-built for e-ink dashboards: number/date formatting, QR codes, collection helpers, i18n.

## Reusable template chunks

Define once (typically in `shared.liquid`), render anywhere — the equivalent of a partial/component:

```liquid
{% template say_hello %}
<h1>Why hello there, {{ name }}!</h1>
{% endtemplate %}

{% render "say_hello", name: "General Kenobi" %}
```

Important: `{% render %}` does **not** auto-inherit the outer scope — pass every variable the chunk needs explicitly, including `trmnl` itself if the chunk uses it:

```liquid
{% render "my_template", trmnl: trmnl %}
```

Shared markup (defined once, prepended before every view renders) is also the natural place for shared `<style>` blocks:

```liquid
<!-- shared.liquid -->
<style>
.shout { text-transform: uppercase; }
</style>

<!-- full.liquid -->
<span class="shout">Brawndo! It's got what plants crave!</span>
```

## Number formatting

- `number_with_delimiter` — thousands separators. `{{ 1234 | number_with_delimiter }}` → `1,234`. Optional args: delimiter char, decimal separator, precision.
- `number_to_currency` — locale-aware currency. `{{ 10420 | number_to_currency }}` → `$10,420.00`; `{{ 152350.69 | number_to_currency: "£" }}` → `£152,350.69`.

Always pair large/updating numbers with the `value--tnums` CSS class (see [trmnl-framework-css.md](trmnl-framework-css.md)) so digit width doesn't jitter between refreshes.

## Dates and time

- `days_ago` — `{{ 3 | days_ago }}` → a date N days in the past; accepts an optional IANA timezone.
- `ordinalize` — adds ordinal suffixes via a `<<ordinal_day>>` placeholder in a strftime-style format string: `{{ "2025-10-02" | ordinalize: "%A, %B <<ordinal_day>>, %Y" }}` → `Thursday, October 2nd, 2025`.
- `l_date` — localizes a date per I18n: `{{ "2025-01-11" | l_date: "%y %b", "ko" }}` → `25 1월`.
- `l_word` — translates a single word: `{{ "tomorrow" | l_word: "ko" }}` → `내일`. `l_date`/`l_word` need the optional `rails-i18n`/`trmnl-i18n` gems present server-side — don't assume every locale works out of the box.

For anything needing the *viewer's own* timezone/locale rather than a fixed one, use the `trmnl.user.time_zone_iana` / `trmnl.user.locale` metadata fields with JavaScript's `toLocaleString` instead of a Liquid filter:

```javascript
const date = new Date("2025-06-09T17:00:00Z"); // always UTC in, format in JS
const timeZone = "{{ trmnl.user.time_zone_iana }}";
const locale = "{{ trmnl.user.locale }}";
console.log(date.toLocaleString(locale, { hour: 'numeric', minute: '2-digit', hour12: true, timeZone, timeZoneName: 'short' }));
```

## Text

- `pluralize` — `{{ "book" | pluralize: 2 }}` → `2 books`; Rails-inflection-aware (`{{ "person" | pluralize: 4 }}` → `4 people`); custom plural form via `plural:`.
- `markdown_to_html` — renders Markdown (via Redcarpet) to HTML, for plugins whose source content is Markdown.

## Data / collections

- `parse_json` — parse a JSON string into a Liquid object: `{% assign value = data | parse_json %}{{ value.name }}`.
- `json` — the reverse: serialize a Liquid object to a JSON string. Also the bridge into inline `<script>` blocks: `const js_object = {{ liquid_object | json }};`.
- `where_exp` — filter a collection by a boolean expression: `{% assign adults = users | where_exp: "user", "user.age >= 18" %}`.
- `find_by` — first match on a key/value, with an optional fallback: `{{ collection | find_by: 'name', 'Ryan' }}` / `{{ collection | find_by: 'name', 'Unknown', 'Not Found' }}`.
- `group_by` — group a collection into a hash keyed by a field: `{{ collection | group_by: 'age' }}`.
- `sample` — a random element from an array.
- `map_to_i` — convert a split string's elements to integers for numeric ops: `{% assign nums = "5,4,3" | split: "," | map_to_i %}`.

## QR codes

`qr_code` renders an inline SVG, auto-tagged with the `qr-code` CSS class for styling:

```liquid
{{ "https://usetrmnl.com" | qr_code }}
{{ url | qr_code: 11, "h" }}   <!-- module size 11, error correction "h" (high, ~30% recovery) -->
```

Error correction levels: `l` (low, ~7%), `m` (medium, ~15%), `q` (quartile, ~25%), `h` (high, ~30%, default). Style with plain CSS targeting `.qr-code` (e.g. absolute-position it in a corner).

## Misc

- `append_random` — appends a random 4-char hex suffix, for unique DOM ids (e.g. multiple chart containers on one screen): `{% assign chart_id = "chart-" | append_random %}` → `chart-a3f2`.
