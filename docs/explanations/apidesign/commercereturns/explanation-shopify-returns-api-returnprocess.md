---
title: 'Shopify Returns API: returnRequest vs returnCreate, and Why Exchanges Need
  returnProcess'
diataxis: Explanation
domain: api-design
topic: commerce-returns
source: DEV.to Tech News
source_url: https://dev.to/fayyaz_ahmed_59771a838089/shopify-returns-api-explained-2026-returns-exchanges-returnprocess-in-graphql-52gf
date: 2026-12-15
keywords:
- knowledge-base
- commerce-returns
- api-design
- explanations
---
# Shopify Returns API: returnRequest vs returnCreate, and Why Exchanges Need returnProcess

Shopify's Admin GraphQL API models a return as the buyer's intent to ship items back, which the merchant then manages end to end: eligibility, approval, tracking, restocking, exchange release, refund. The object model has three traps that trip up integration developers — who approves what, what actually *creates* the outbound exchange shipment, and which items can legally come back.

## The Return object and its hard limits

- Scope: `read_returns` (writes need `write_returns`); each return belongs to an **order** and holds `returnLineItems` plus `exchangeLineItems`.
- **Only fulfilled items can be returned** — for unfulfilled items you edit the order instead. Query `returnableFulfillments` with an order ID to get the returnable fulfillment line item IDs.
- Once a return exists, its **reasons and fees cannot be changed**.
- A **reverse fulfillment order** is the work needed to process the return; a **reverse delivery** is the physical package going back.

## Status machine: which mutation drives each transition

| Status | Mutation(s) |
|---|---|
| `REQUESTED` | `returnRequest` — buyer asks; merchant must approve or decline |
| `OPEN` | `returnCreate`, or approval of a requested return |
| `DECLINED` | decline |
| `CANCELED` | cancel |
| `CLOSED` | process or close |

The key distinction: `returnRequest` models an in-Shopify approval flow, while `returnCreate` **starts at OPEN** because approval already happened outside Shopify (e.g. in your own support tool) — and it also creates the reverse fulfillment order in one step.

## Exchanges: intent vs confirmation — the `returnProcess` trap

Calling `returnCreate` with `exchangeLineItems` **only records the intent**: the exchange is unconfirmed and *no fulfillment orders exist for it*. The mutation that actually makes the exchange real is `returnProcess` (available since API version **2025-07**): it

1. confirms the returned and exchanged items,
2. decides each item's disposition (e.g. restocking),
3. **creates the fulfillment orders** for the exchange,
4. records everything in the merchant's financial reports.

Older return apps that predate `returnProcess` should migrate to it. Exchange holds are narrow: Shopify puts an exchange on hold **only when the buyer owes money** (send an invoice, then release the hold); even or refundable exchanges are never held.

## Webhooks and observed error behavior

Follow the lifecycle with the returns webhooks: `returns/request`, `returns/approve`, `returns/process`.

Live tests from the source review (dev store, `read_returns` + `write_returns` scopes) confirm the validation surface:

- `returnCreate` without a reason → *"either a return reason or a return reason definition must be provided"* — always send a reason or reference a reason definition (store defaults: "Changed my mind", "Too small", "Too big", …).
- `returnCreate` / `returnCalculate` against a bad order ID → `BAD_REQUEST` "Order was not found"; nothing partial is created.

## API design takeaways

A return workflow splits naturally into **intent** (`returnRequest`/`returnCreate`), **logistics** (reverse fulfillment orders/deliveries), and **commitment** (`returnProcess` as the single transactional confirm-and-fulfill step). Making confirmation explicit — rather than implicit in creation — keeps financial records and fulfillment orders consistent, and holds for buyer-owes-money are the only manual gate.

## References

- Original article: [Shopify Returns API Explained (2026): Returns, Exchanges & returnProcess in GraphQL — DEV.to](https://dev.to/fayyaz_ahmed_59771a838089/shopify-returns-api-explained-2026-returns-exchanges-returnprocess-in-graphql-52gf)
- Official API surface: [Shopify Admin GraphQL API reference](https://shopify.dev/docs/api/admin-graphql)
- Related: [[explanation-x402-agentic-payments-brave-search-api]] (api-design)
