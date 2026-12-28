<!-- Template: every row and line below the headings is an illustrative sample. Replace it with this project's content; never copy the sample terms, decisions, or history. Drop this comment. -->

# Ubiquitous Language

> The readable index of this project's glossary. The terms themselves live in
> `research/glossary/` (one YAML scheme per bounded context); the **Terms at a glance**
> table below is generated from those files on every `/ubiquitous-language` run.
> Edit the YAML, not the table.

## Schemes

| Scheme | Title | Authority | File |
|---|---|---|---|
| `billing` | Billing | ddd | [glossary/billing.yml](glossary/billing.yml) |

## Terms at a glance

Generated from the schemes, one table per scheme.

### Billing

| Term | Definition | Avoid | Status | Id |
|---|---|---|---|---|
| **Purchase Request** | A buyer organization's request to purchase items, prior to approval. | order | accepted | `billing/purchase-request` |
| **Customer** | The buyer organization that submits Purchase Requests. | account, client | accepted | `billing/customer` |
| **Hold** | A pause a Reviewer places on a Purchase Request. | | proposed | `billing/hold` |

## Example dialogue

> **Dev:** "When a Customer submits a Purchase Request, who approves it?"
> **Domain expert:** "A Reviewer in finance. Until then it's only a Purchase Request; it becomes an Order in Fulfillment once approved."

## Flagged ambiguities

Append-only.

- `account` was used for both **Customer** and **User**; resolved 2026-11-29 as separate terms (decision `2026-11-29-split-account`).

## Recent decisions

| Decision | Affects |
|---|---|
| [2026-11-29-split-account](decisions/2026-11-29-split-account.md) | `billing/customer`, `billing/user` |

## History

Append-only, one line per run.

- 2026-11-29 — created `billing`; split `account`; adopted `Purchase Request` from the Billing canvas.
