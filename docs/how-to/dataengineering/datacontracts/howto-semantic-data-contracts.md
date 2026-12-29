---
title: Add semantic meaning to data contracts
diataxis: How-to Guide
domain: data-engineering
topic: data-contracts
source: DZone
source_url: https://feeds.dzone.com/link/23558/17578018/semantic-data-contracts
date: '2026-12-29'
keywords:
- knowledge-base
- data-contracts
- data-engineering
- how-to
---
# Add semantic meaning to data contracts

A schema checks shape: names, types, precision, and nullability. It does not establish what values mean. Two `gross_revenue decimal(18,2)` columns can both be valid schemas while representing USD thousands per order per day and EUR millions per month. Joining or comparing them can then produce plausible but wrong results without a type error.

## Put machine-readable semantics in the contract

The article recommends four fields:

- **Grain:** what one row represents, such as one row per order per day.
- **Unit and scale:** currency and magnitude, such as USD in thousands.
- **Time basis:** calendar, event versus posting date, and timestamp timezone.
- **Lineage:** source and when the recorded history begins.

Example from the article:

```yaml
dataset: orders_daily
grain: one row per order per day
columns:
  - name: gross_revenue
    type: decimal(18, 2)
    unit: USD
    scale: thousands
    time_basis: order_date in UTC, calendar day
lineage:
  source: erp.sales_orders
history_starts: 2021-01-01
```

The example declares meaning that a structural schema cannot hold. It is a contract format illustration, not a claim that a particular validation library already supports these fields.

## Let AI draft, but require owner approval

AI can draft metadata from three weak evidence sources:

1. Query logs: `GROUP BY` and join patterns reveal assumed grain.
2. Documentation and column comments: units, currencies, and period definitions.
3. Value distributions: candidate ranges can expose a scale stored in millions versus units.

Attach a confidence note to each drafted field. A data owner must correct and approve the draft; the approved version becomes the contract of record. Re-infer at onboarding and after upstream changes to scale or grain. Documentation can drift from loaded data, and distributions can mislead after a source-system change.

## Validate before a join or comparison

The article's illustrative Python check is:

```python
def validate_join(left, right):
    if left.grain != right.grain:
        raise ContractViolation(
            f"Grain mismatch: {left.name} is {left.grain}, "
            f"{right.name} is {right.grain}. "
            "Aggregate to a shared grain first."
        )
    for field in shared_measures(left, right):
        a = left.column(field)
        b = right.column(field)
        if (a.unit, a.scale) != (b.unit, b.scale):
            raise ContractViolation(
                f"Unit mismatch on {field}: {a.unit} in {a.scale} "
                f"vs {b.unit} in {b.scale}."
            )
```

This is pseudocode, not a drop-in validator: `ContractViolation`, `shared_measures`, and the contract objects must be supplied by the surrounding system. The intended checks are:

- **Unit mismatch:** block the union/comparison or require an explicit, reviewable conversion.
- **Join fan-out:** compare declared grains and reject pairings that would inflate rows without warning.
- **Incomplete coverage:** use lineage history start dates to flag queries that request unavailable periods.

Run checks at build time and query time, with errors naming the field, both values, and the datasets involved.

## Evaluate and roll out gradually

Measure four things:

1. Metadata accuracy against an expert-written gold sample, reported separately for grain, unit, and time basis.
2. Catch rate, after manually classifying logged blocks and flags as real catches or false alarms.
3. False-block rate, especially how often engineers override a block and are right.
4. Trust behavior, such as whether analysts still hand-check figures after validation passes.

Start in flag/observation mode, review flags, and promote checks to blocking one at a time as false alarms fall. A strict layer can otherwise stop production pipelines over metadata disputes.

## References

- [DZone: Semantic Data Contracts for Reliable Data](https://dzone.com/articles/semantic-data-contracts)
- [Assigned DZone feed link](https://feeds.dzone.com/link/23558/17578018/semantic-data-contracts)
