# Ubiquitous Language

Human index generated from `research/glossary/`.

## Schemes

| Scheme | File | Authority |
|---|---|---|
| Billing | `research/glossary/billing.yml` | `ddd` |

## Terms at a glance

| ID | Canonical term | Avoid (`hiddenLabel`) | Status | Definition |
|---|---|---|---|---|
| `billing/purchase-request` | Purchase Request | `order` | accepted | A buyer organization's request to purchase items, prior to approval. |
| `billing/customer` | Customer | `account` | accepted | The buyer organization billed for approved Purchase Requests. |
| `billing/user` | User | `account` | accepted | An individual person who authenticates to submit or review requests. |

## Flagged ambiguities

- `account` refers to both `Customer` (organization) and `User` (login identity).

## History

- 2026-11-30: Initialized Billing scheme from DDD canvases.
