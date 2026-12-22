# factory-sandbox

A tiny text-helpers library. The software factory runs practice tickets against it, so
nothing here is used anywhere.

## Use

```js
import { slugify, titleCase, truncate } from "./src/text.js";

titleCase("hello wORLD"); // "Hello World"
truncate("a longer sentence", 10); // "a longe..."
slugify("Hello, World!"); // "hello-world"
```

| Function | What it does |
|---|---|
| `titleCase(input)` | Capitalises the first letter of each word and lower-cases the rest |
| `truncate(input, max)` | Cuts text to `max` characters, ending in `...` when it was cut |
| `slugify(input)` | Builds a URL slug: lower-case, hyphens between words, nothing but a-z, 0-9 and hyphens |

## Develop

Node 20 or later, no dependencies to install.

```sh
npm test    # runs node --test
```
