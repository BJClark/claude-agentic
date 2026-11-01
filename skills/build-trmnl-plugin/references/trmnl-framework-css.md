# TRMNL Framework: The Design System / Component Reference

The Framework is a CSS component library purpose-built for e-ink rendering — grayscale-via-dithering instead of color, responsive variants keyed to bit-depth as well as screen size. It ships at `https://usetrmnl.com/css/latest/plugins.css` (+ `plugins.js`) and is what every `.liquid` template should be built from rather than ad-hoc CSS.

## Base structure

Every view is nested `screen` → `view` → `layout`:

```html
<div class="screen">
  <div class="view view--full">
    <div class="layout">
      <!-- content -->
    </div>
  </div>
</div>
```

`view--{size}` must be one of the four sizes a plugin server/template set is expected to produce: `view--full`, `view--half_horizontal`, `view--half_vertical`, `view--quadrant`. These map 1:1 to `full.liquid` / `half_horizontal.liquid` / `half_vertical.liquid` / `quadrant.liquid`.

A `title_bar` (icon + title + optional instance name) is typically a sibling of `view`, inside `screen`, not inside `layout`:

```html
<div class="title_bar">
  <img class="image" src="https://usetrmnl.com/images/plugins/trmnl--render.svg" />
  <span class="title">Plugin Title</span>
  <span class="instance">Instance Title</span>
</div>
```

## Layout (flex-based arrangement)

- `layout layout--row` / `layout layout--col` — horizontal/vertical flex.
- Alignment: `layout--left/right/top/bottom`, `layout--center` (both axes), `layout--center-x`/`layout--center-y` (single axis).
- Stretch: `layout--stretch` (both axes), `layout--stretch-x`, `layout--stretch-y`.
- Grid alternative: `grid` + child `row`/`col` classes for tabular arrangements.

## Components

- **`value`** — the hero metric/number. Sizes: `value--small/large/xlarge/xxlarge/xxxlarge`. `value--tnums` forces tabular (monospaced) numerals — always use it for numbers that update, so digit width doesn't jitter.
- **`label`** — small tag/badge text. Variants: `label--outline`, `label--underline`, `label--gray`, `label--inverted`, plus `label--small`.
- **`title_bar`** — see above.
- **`item`** — a list row (e.g. calendar event, task). `item--emphasis-1/2/3` progressively darkens the meta bar for visual priority.
- **`richtext`** — prose blocks; `richtext--center`/`richtext--left`, paired with `content content--center` etc. Combine with `data-content-limiter="true"` on `.content` to auto-shrink text to fit available height instead of overflowing.
- **`table`** / **`table--large`** (taller rows) — for tabular data; `data-table-limit="true"` caps visible rows.
- **`divider`** — auto-detects the correct on-white/on-light/on-dark/on-black contrast variant from its parent's `bg--*` class; override manually with `divider--on-{white|light|dark|black}` (also `divider--v` for vertical).
- **`image`** — `image--fill`/`image--contain`/`image--cover` for object-fit; `image-dither` applies Floyd-Steinberg-style dithering for a grayscale illusion on 1-bit displays; combine with `rounded` for rounded corners.
- **`mashup`** — combining multiple plugins into one screen: `mashup--2x2`, `mashup--1Lx1R`, `mashup--2Lx1R`, `mashup--1Lx2R`, `mashup--1Tx1B`, `mashup--1Tx2B`, `mashup--2Tx1B`, each pairing `view--quadrant`/`view--half_horizontal`/`view--half_vertical` children appropriately. This is a platform-level composition mechanism, not something a single plugin's own templates need to implement — but knowing the vocabulary matters when a plugin is meant to coexist well with others on a shared screen.

## Responsive variants — the part unique to e-ink

Three independent axes compose via colon-prefixes, and can be combined in any order:

- **Size** (mobile-first, cascades up): `md:`, `lg:` — e.g. `w--8 md:w--16 lg:w--24`.
- **Orientation**: `portrait:` — e.g. `flex--row portrait:flex--col`.
- **Bit-depth**: `1bit:`, `2bit:`, `4bit:` — targets the display's actual grayscale capability, e.g. `1bit:bg--black 2bit:bg--gray-45 4bit:bg--gray-75` renders progressively lighter as more bits are available. **Build the 1-bit case first** (pure black/white, dithered patterns for "gray"), then layer `2bit:`/`4bit:` refinements as enhancement — never assume 4-bit and let 1-bit devices degrade unpredictably.

Combined example: `md:portrait:4bit:flex--col`.

Visibility: `hidden`, `visible`, `block`, `flex`, `grid`, `inline`, `inline-block`, `table` — all responsive-prefixable the same way.

## Color & spacing utilities

- `bg--{shade}` / `text--{shade}`: `black`, `white`, and 16 gray steps (`gray-10` through `gray-75`) — all rendered via dither patterns on 1-bit displays, not true grayscale values.
- `text--left/center/right/justify`.
- `gap`, `gap--xsmall/small/medium/large/xlarge/xxlarge` on `grid`/`flex` containers; arbitrary pixel gaps via `gap--[Npx]` (not responsive-prefixable).
- Size: `w--full`/`w--auto`, `h--full`/`h--auto`, `w--min-{n}`/`w--max-{n}`, `h--min-{n}`/`h--max-{n}`.
- `aspect--{ratio}` (e.g. `aspect--1/1`, `aspect--16/9`) for the CSS `aspect-ratio` property.
- `screen--scale-{xsmall|...|large}` for overall density scaling of an entire screen.
- `text-stroke` / `text-stroke--{small|medium|large|xlarge}` for outlined large numerals (e.g. big `value` displays needing definition against a busy background).

## Fonts

If not using framework defaults, TRMNL recommends the "Inter" Google Font for visual consistency with the in-browser markup editor:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;350;375;400;450;600;700&display=swap" rel="stylesheet">
```
