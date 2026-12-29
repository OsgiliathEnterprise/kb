---
title: Query a B2B SaaS Auto-Renewal Benchmark API
diataxis: How-to Guide
domain: api-design
topic: api-fundamentals
source: DEV.to Tech News
source_url: https://dev.to/trackdealsignal/we-analyzed-201-b2b-saas-auto-renewal-clauses-547-lock-in-more-than-30-days-early-open-dataset-54hf
date: '2026-12-29'
keywords:
- knowledge-base
- api-fundamentals
- api-design
- how-to
---
# Query a B2B SaaS Auto-Renewal Benchmark API

The article describes an open dataset and free, no-authentication JSON API for benchmarking written non-renewal notice windows across 201 major B2B SaaS and enterprise AI vendors. The dataset is CC BY 4.0; an OpenAPI 3.1 document, CSV/JSON repository, and archived snapshot are also listed.

## Query the live summary

```bash
curl -s https://www.trackdealsignal.com/api/public/benchmarks | jq '.summary'
```

The API endpoint is `https://www.trackdealsignal.com/api/public/benchmarks`; use the linked OpenAPI document to inspect the available schema before building a vendor-record query. The article's example requests only `.summary`.

## What the benchmark says

- Mean upper-bound written notice window: **47.2 days**.
- **110 of 201 vendors (54.7%)** require more than 30 days' written notice.
- A review only 14–30 days before the billing date can therefore be after the cancellation deadline.

The important contract date is often the **written non-renewal notice cutoff**, not the invoice or renewal date. Notice windows commonly are 30, 45, 60, or 90 days. Some agreements require delivery to a designated billing or legal email address by 11:59 PM in the vendor's time zone; cancelling in a dashboard may not count.

## Querying is not contract advice

Published standard terms are benchmark guidance only. **Executed Order Forms supersede published standard terms.** Verify the signed agreement before sending a written non-renewal notice. Also check multi-year or enterprise price uplift escalators and seat true-up versus true-down asymmetry: adding seats may be self-serve, while reducing seats can require notice before the cutoff.

The article lists browser utilities for clause checking and cutoff calculation, but those tools do not replace review of the executed contract.

## References

- [DEV.to: We analyzed 201 B2B SaaS auto-renewal clauses](https://dev.to/trackdealsignal/we-analyzed-201-b2b-saas-auto-renewal-clauses-547-lock-in-more-than-30-days-early-open-dataset-54hf)
- [Live JSON API](https://www.trackdealsignal.com/api/public/benchmarks)
- [OpenAPI 3.1 specification](https://www.trackdealsignal.com/openapi.json)
- [Interactive benchmark report](https://www.trackdealsignal.com/reports/2027-saas-auto-renewal-benchmark)
- [Dataset repository: 201-row CSV and JSON](https://github.com/shixinquanwpx-design/trackdealsignal-saas-renewal-benchmarks)
- [Archived snapshot, Zenodo v1.1.0 DOI](https://doi.org/10.5281/zenodo.25711518)
- [Auto-Renewal Clause Checker](https://www.trackdealsignal.com/tools/auto-renewal-clause-checker)
- [Renewal Notice Cutoff Calculator](https://www.trackdealsignal.com/tools/renewal-notice-calculator)
