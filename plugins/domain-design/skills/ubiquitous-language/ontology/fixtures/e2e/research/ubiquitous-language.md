# Ubiquitous Language

> The readable index of this project's glossary. The terms live in `research/glossary/`; the table below is generated from those files. Edit the YAML, not the table.

## Schemes

| Scheme | Title | Authority | File |
|---|---|---|---|
| `billing` | Billing | glossary | [glossary/billing.yml](glossary/billing.yml) |

## Terms at a glance

### Billing

| Term | Definition | Avoid | Status | Id |
|---|---|---|---|---|
| **Purchase Request** | A request by a Requester to spend an amount, which needs approval. | order | proposed | `billing/purchase-request` |
| **Approval** | A record that one person approved one Purchase Request. | | proposed | `billing/approval` |
| **Approver** | A person who gives an Approval on a Purchase Request. | reviewer | proposed | `billing/approver` |
| **Requester** | The person a Purchase Request belongs to, who cannot approve it. | | proposed | `billing/requester` |
| **Purchase Request Status** | The lifecycle state of a Purchase Request, one of draft, pending or approved. | | proposed | `billing/purchase-request-status` |
| **Submit** | The action that makes a draft Purchase Request pending. | | proposed | `billing/submit` |
| **Approve** | The action by which an Approver gives an Approval. | | proposed | `billing/approve` |
| **Amount** | The money value of a Purchase Request, held in cents. | | proposed | `billing/amount` |
| **Approval Threshold** | The Amount, 1,000,000 cents, above which a Purchase Request needs two Approvals. | | proposed | `billing/approval-threshold` |
| **Required Approvals** | The number of distinct Approvers a Purchase Request needs before it is approved, two above the Approval Threshold and one otherwise. | | proposed | `billing/required-approvals` |

## Example dialogue

> **Dev:** "When a Requester submits a Purchase Request, can they approve it?"
> **Domain expert:** "No. Another person, the Approver, has to give the Approval."

## Flagged ambiguities

Append-only.

- `order` and **Purchase Request** name one thing; proposed 2026-12-16, not confirmed (decision `2026-12-16-name-purchase-request`).
- `reviewer` and **Approver** name one person; proposed 2026-12-16, not confirmed (decision `2026-12-16-name-approver`).
- **Submit** narrowed to draft Purchase Requests, and `pending` widened to include a Purchase Request short of its Required Approvals; proposed 2026-12-16, not confirmed (decision `2026-12-16-two-approver-large-purchase-requests`).

## Recent decisions

| Decision | Affects |
|---|---|
| [2026-12-16-two-approver-large-purchase-requests](decisions/2026-12-16-two-approver-large-purchase-requests.md) | `billing/purchase-request`, `billing/approve`, `billing/submit`, `billing/purchase-request-status` |
| [2026-12-16-name-purchase-request](decisions/2026-12-16-name-purchase-request.md) | `billing/purchase-request` |
| [2026-12-16-name-approver](decisions/2026-12-16-name-approver.md) | `billing/approver` |

## History

Append-only, one line per run.

- 2026-12-16: created `billing` with 8 proposed concepts from the PILOT-1 research.
- 2026-12-16: added Approval Threshold and Required Approvals (proposed); proposed narrowing Submit and a scopeNote on pending, from the PILOT-1 tech spec.
