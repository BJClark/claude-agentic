# Terminology observed

How research-codebase records the domain words the code uses, matched against the project glossary.

## Worker brief (Explore, haiku)

"Read-only. In <scope paths>, list the domain terms the code uses: nouns, states, and events from class, function, field, and file names; status and enum string literals; table and column names; event names; user-facing strings and docstrings; test and scenario names. Skip framework and plumbing words (handler, service, client, builder, repository, manager, utils) unless the business itself uses them. Group variants of one word (`OrderBuilder`, `order_builder.py`, `order`). Put the values of one state field in one row (`status: draft, submitted, pending`). Return up to 30 rows as JSON: `{term, forms: [...], locations: ["repo-relative file:line", up to 3], use: "one line on how the code uses it"}`."

## Matching (you do this, not the worker)

Split each form on case and underscores, lowercase it, and compare the term and its head word with the label table from Step 2. The first rule that fits wins:

| The code's word | Glossary column | Action |
|---|---|---|
| a prefLabel or altLabel of a concept in this scope's scheme | the concept id | `none` |
| a hiddenLabel of a concept | the concept id, "code uses the hidden label" | `none` (the glossary already records it; the code naming is a fact for the doc, not a glossary change) |
| names an existing concept but is none of its labels | the concept id | `add hiddenLabel` |
| a prefLabel only in another scheme, used here with a different meaning | both ids | `reconcile` |
| a term in a DDD canvas but not in the glossary | `new in <scheme>`, source the canvas | `propose concept` |
| in neither | `new in <scheme>`, or `new` with no glossary | `propose concept` |

The same word as a prefLabel in another scheme, used with that scheme's meaning, is the normal cross-context case: `none`, cite that id. A deprecated concept's label is `reconcile`, citing what replaced it.

## Section format

In the research doc, a table and then the drift rows that need action:

```markdown
## Terminology observed

Matched against research/glossary/ (billing, fulfillment). 9 terms: 4 match, 5 need action.

| Term in code | Where | Glossary | Action | Meaning in the code |
|---|---|---|---|---|
| OrderBuilder, OrderValidator | src/billing/order_builder.py:6, order_validator.py:9 | billing/purchase-request (code uses the hidden label "order") | none | builds and checks a Purchase Request at intake |
| account_id | src/billing/order_builder.py:12 | billing/customer (code uses the hidden label "account") | none | payload key copied into customer_id |
| Reviewer | features/purchase_request_approval.feature:4 | new in billing (canvas term) | propose concept | finance user who approves or rejects |
| status: draft, submitted | src/billing/purchase_request.py:9, intake_handler.py:15 | new in billing | propose concept | Purchase Request lifecycle states before approval |

Drift rows:
- Reviewer → new in billing — propose concept — finance user who approves or rejects Purchase Requests (canvas: research/ddd/06-canvases.md)
- status: draft, submitted → new in billing — propose concept — Purchase Request lifecycle states before approval (src/billing/purchase_request.py:9, intake_handler.py:15)
```

Keep one row per state field, listing its values; `/ubiquitous-language` decides whether each value is its own concept. Use repo-relative paths. Each drift row is `term → concept id or "new in <scheme>" — action — one-line meaning (source)`, the format `/grill-me` and `/ubiquitous-language` use. Only rows whose action isn't `none` are handed off. With no glossary, say so in the first line and use `new` as the scheme.
