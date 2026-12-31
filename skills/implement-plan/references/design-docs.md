# Design documents

A repository can hold documents about how the product is meant to work: domain design (sub-domains, bounded contexts, canvases, a context map), a story map, a glossary, decision records, `.feature` files. Names and places differ per project, so do not look only at `research/ddd/06-canvases.md` or `.jeff/STORY_MAP.md`.

## Find them

Run once, from the root of the checkout:

```sh
git ls-files \
  | grep -iE '(^|/)(ddd|adrs?|decisions|glossary)/[^/]*\.(md|ya?ml)$|(story[-_ ]?map|ubiquitous-language|bounded-context|context-map|canvas|event-?storming).*\.md$|\.feature$' \
  | grep -vE '\.draft\.md$|(^|/)(node_modules|vendor|deps|fixtures|prompts|\.claude)/'
```

If it prints nothing, carry on without them. Do not mention it and do not write any. When the product has other repositories checked out beside this one, run it there too: the documents often live in only one of them.

## Read only what the work touches

List a long file's headings first (`grep -n '^#'`), then read:

- the canvas of the bounded context, and of the aggregates that change: rules, invariants, commands, events, states
- that context's relationships on the context map
- the step and the release on the story map, with what the map says goes wrong there
- decision records on the subject, and glossary terms for the words in use

## Use them

- **Rules and invariants** become acceptance criteria, and each one the change touches gets a test.
- **The story map** sets scope: name the user, step and release. What it puts in a later release is out of scope, unless the ticket asks for it.
- **The context map** says how one context may reach another.
- **Cite** the file and heading for every statement taken from one.

## When they disagree

The documents say what was intended, and the code says what is. They can be out of date. The ticket goes before both. Say so openly when they contradict each other in a way that changes the work: research reports it as a fact, a spec or plan takes the side of the ticket or of the newer accepted decision, and asks when neither settles it. Never depart from a document silently. Never change behavior the ticket does not mention only because a document describes it differently.
