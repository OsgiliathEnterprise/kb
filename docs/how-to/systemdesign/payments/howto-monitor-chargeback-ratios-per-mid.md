---
title: Build a Per-MID Chargeback Ratio Monitor Across Acquirers
diataxis: How-to Guide
domain: system-design
topic: Payments
source: DEV.to Tech News
source_url: https://dev.to/chargebacks911/building-a-per-mid-chargeback-ratio-monitor-across-multiple-acquirers-lg5
date: '2026-12-30'
keywords:
- knowledge-base
- Payments
- system-design
- how-to
---
# Build a Per-MID Chargeback Ratio Monitor Across Acquirers

A blended chargeback ratio can hide a high-risk merchant ID. The useful evaluation grain is **MID × card network × period**, because network monitoring programs generally evaluate each network and merchant separately.

![Per-MID chargeback ratio pipeline](chargeback-ratio-pipeline.svg)

## Pipeline procedure

1. **Land raw acquirer feeds untouched.** Preserve the source, ingestion timestamp, and raw payload so history can be reprocessed after mapping changes.
2. **Map MID aliases.** Keep acquirer, alias, canonical MID, and effective dates in an alias table. Quarantine unresolved aliases and alert instead of silently undercounting.
3. **Map stages and reason codes explicitly.** Fail loudly on unknown values. Keep `first_chargeback`, `pre_arb`, `arbitration`, and `reversal` distinct; only first chargebacks belong in the ratio numerator.
4. **Deduplicate on network identifiers.** The article uses `(network, arn, stage)`, then `(acquirer, network_case_id, stage)` as fallback. If neither exists, flag fuzzy matches on MID, amount, currency, transaction date, and reason code for review.
5. **Keep transaction counts separate.** Settlement reports usually provide the denominator independently of dispute feeds. Bucket chargebacks by the date received/reported unless the network formula says otherwise.
6. **Compute `first_chargebacks / prior_month_transactions` per MID and network.** Return a first-class `missing_denominator` status when the denominator is absent or zero; never silently render it as 0%.
7. **Apply thresholds as configuration.** A breach can require both the ratio threshold and a minimum chargeback count. Check acquirer agreements for stricter internal limits.
8. **Track feed freshness.** Alert when a source's maximum `received_at` lags its expected cadence, because a stale feed can make a MID look artificially healthy.

## Recovery does not erase the ratio event

Under the network rules described in the article, a won representment can return funds while the original chargeback still counts toward the ratio. Keep recovery rate and ratio as separate metrics; do not filter the numerator by `outcome`.

For early warning, the article projects `chargebacks_so_far / days_elapsed * days_in_month` and divides by prior-month transactions. Label this as a crude projection because chargebacks are lumpy and lag the underlying transactions.

## References

- [Original article: Building a Per-MID Chargeback Ratio Monitor Across Multiple Acquirers](https://dev.to/chargebacks911/building-a-per-mid-chargeback-ratio-monitor-across-multiple-acquirers-lg5)
