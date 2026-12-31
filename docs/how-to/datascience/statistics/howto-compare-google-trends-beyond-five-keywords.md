---
title: Compare More Than Five Google Trends Keywords with an Anchor
diataxis: How-to Guide
domain: data-science
topic: statistics
source: DEV.to Tech News
source_url: https://dev.to/anton_campen/how-to-compare-more-than-5-keywords-in-google-trends-on-one-scale-1jn
date: '2026-12-30'
keywords:
- knowledge-base
- statistics
- data-science
- how-to
---
# Compare More Than Five Google Trends Keywords with an Anchor

Google Trends returns relative values normalized to 100 and limits each comparison to five terms. Every request also scales its own highest point to 100, so raw values from separate charts are not directly comparable.

![Google Trends anchor scaling](google-trends-anchor-scaling.svg)

## Procedure

1. **Choose an anchor keyword** already measured in a reference batch and present in every later batch. Prefer a medium-sized keyword with useful variation; a very large anchor can be rounded to zero when paired with a larger term.
2. **Request each batch separately.** The reference batch defines the scale; later batches contain the anchor plus up to four new terms.
3. **Align shared dates and compute the scale factor from totals.** Intersect the two time-series indexes and divide the anchor's sum in the reference batch by its sum in the new batch. Do not use one rounded point as the factor. For example, anchor totals of 40 and 80 give `40 / 80 = 0.5`.
4. **Re-check zeros and unstable anchors.** Use a smaller anchor for keywords rounded to zero. Avoid chaining anchors, which multiplies rounding error.
5. **Keep the period and region fixed.** A moving `today 12-m` window can shift between requests, and values from different countries are not directly comparable. Align on identical dates and geography.
6. **Normalize only after alignment.** Divide all combined values by the overall maximum and multiply by 100 for display. Retain aligned raw values for analysis.

```python
common = new_df.index.intersection(reference_df.index)
factor = reference_df.loc[common, ANCHOR].sum() / new_df.loc[common, ANCHOR].sum()
for keyword in new_keywords:
    result[keyword] = new_df[keyword] * factor
# Normalize only after every batch shares the reference scale.
result = result / result.max().max() * 100
```

The article uses the unofficial `pytrends` client, whose repository was archived in 2025, and reports frequent `429` errors. Use retries and backoff, avoid rapid request bursts, and treat sampling and integer rounding as sources of uncertainty. The results make keywords comparable with each other; they do not recover absolute search volumes.

## References

- [Original article with Python implementation and failure modes](https://dev.to/anton_campen/how-to-compare-more-than-5-keywords-in-google-trends-on-one-scale-1jn)
