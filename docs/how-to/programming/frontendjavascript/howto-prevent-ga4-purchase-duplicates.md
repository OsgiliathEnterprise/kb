---
title: Prevent Duplicate GA4 Purchase Events on Thank-You Page Refreshes
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/manjeetahuja/a-page-refresh-just-doubled-your-revenue-in-ga4-4eco
date: '2026-12-30'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Prevent Duplicate GA4 Purchase Events on Thank-You Page Refreshes

## Problem

A purchase event that fires on every thank-you-page load counts the same order again when the visitor refreshes. GA4 revenue can then exceed paid orders in the store backend even though the checkout itself works.

![GA4 purchase deduplication flow](ga4-purchase-dedup-flow.svg)

## Procedure

1. **Always send a real `transaction_id`.** Use the store's order ID; never send a blank or fabricated value. GA4 can use the ID to recognize repeated transaction data, and it provides a key for reconciliation.
2. **Prefer one backend event after payment verification.** Fire the purchase once when the order is confirmed, rather than treating every page view as a new transaction.
3. **If the event must remain in the browser, guard it.** Use a per-order `sessionStorage` key so a refresh in the same browser session does not push the event again.

```javascript
const key = "purchase_sent_" + order.id;

if (!sessionStorage.getItem(key)) {
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({
    event: "purchase",
    ecommerce: {
      transaction_id: order.id,
      value: order.total,
      currency: "INR",
      items: order.items,
    },
  });
  sessionStorage.setItem(key, "1");
}
```

The browser guard is a seatbelt, not the whole control: it does not cover every new browser, cleared storage, blocked script, or consent choice.

4. **Reconcile weekly.** Compare paid backend orders with GA4 purchase events/transactions for the same date range. Treat the backend order list as the source of truth for money and GA4 as a behavioral signal.

```text
GA4 purchase count > paid order count -> investigate duplicate firing
GA4 purchase count << paid order count -> investigate missing events, consent, or blocking
```

Perfect agreement is not expected because ad blockers and consent choices can suppress browser events.

## References

- [DEV.to source article: GA4 purchase duplicates after refresh](https://dev.to/manjeetahuja/a-page-refresh-just-doubled-your-revenue-in-ga4-4eco)
