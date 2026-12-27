---
title: Separate source_date, checked_at, and row status in data pages
diataxis: Explanation
domain: data-engineering
topic: Data-Quality
source: DEV.to Tech News
source_url: https://dev.to/vvvvking/your-page-says-checked-nov-25-one-row-behind-it-is-84-days-old-2026-4279
date: '2026-12-26'
keywords:
- knowledge-base
- Data-Quality
- data-engineering
- explanations
---
# Separate source_date, checked_at, and row status in data pages

A single page-level “checked” date hides different kinds of time. `source_date` says when the underlying data was produced; `checked_at` says when a person or process verified it; page build time says when the HTML was generated. In the article's example, nine rows exist, eight were checked on November 25, and the AWS H100 row's source data is from September 29—reported as 84 days old in the December 22 audit—despite the fresh-looking page header.

A December 21–22 recheck still had seven of eight checkable rows unchanged. Vast.ai's A100 price moved from $0.84 to $0.74, a 12% decrease, while AWS remained at $6.88 and unverified.

## Row-level metadata model

Store freshness per row:

```json
{
  "source_date": "2026-09-29",
  "checked_at": "2026-11-25",
  "status": "UNVERIFIED"
}
```

Use statuses such as `OK`, `DRIFTED`, and `UNVERIFIED`, with a separate recheck cadence for each row. Show the oldest source date in the page header and compute age in the browser from ISO dates rather than freezing age at build time. An API such as `GET /v1/models` can expose `generated_at`; comparing that value with the HTML feed's `Last-Modified` header can expose stale rebuilds.

A single page date is adequate only when every row is rebuilt from the same source run. Otherwise, row-level provenance is necessary to avoid reporting stale data as freshly verified.

## References

- [DEV.to: Your page says checked November 25—one row behind it is 84 days old](https://dev.to/vvvvking/your-page-says-checked-nov-25-one-row-behind-it-is-84-days-old-2026-4279)
