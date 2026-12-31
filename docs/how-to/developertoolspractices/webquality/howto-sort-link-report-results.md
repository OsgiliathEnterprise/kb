---
title: Classify link-checker results so 403 responses are not false broken links
diataxis: How-to Guide
domain: developer-tools-practices
topic: web-quality
source: DEV.to Tech News
source_url: https://dev.to/michael1980/403-is-not-a-broken-link-how-to-sort-a-link-report-so-people-trust-it-fff
date: '2026-12-31'
keywords:
- knowledge-base
- web-quality
- developer-tools-practices
- how-to
---
# Classify link-checker results so 403 responses are not false broken links

A link report becomes unreliable when every non-200 response is called broken. The article instead separates **broken**, **unverifiable**, **redirect**, and **broken but recheck** results.

## Classification procedure

1. Classify `404`, `410`, DNS failure, and connection refusal as **broken**.
2. Classify `401`, `403`, `405`, `406`, `429`, `451`, and `999` as **unverifiable**; open important links manually.
3. Classify every redirect, especially chains or cross-host jumps, as **redirect** and update the link to the final URL.
4. Classify `500` and above or timeouts as **broken but recheck** before editing anything.
5. Send `HEAD` first and repeat a failed request with `GET`, because some servers reject `HEAD` for pages that exist.

## Why the distinction matters

In the article's bounded sample of 40 python.org pages, 7,402 checks produced 19 broken links, 127 redirects, 49 unverifiable links, and 72 insecure-HTTP warnings. A two-state report would have called 68 links broken, including the 49 that could not actually be verified. These numbers describe only that sample.

Fix internal broken links first, then broken external links on high-traffic pages, internal redirect chains, and finally only the unverifiable links that matter.

The linked Apify checker accepts a configuration such as:

```json
{
  "startUrls": ["https://your-site.example"],
  "maxPagesPerSite": 100,
  "onlyBroken": false,
  "reportUnverifiable": true
}
```

It inspects server HTML only, so links injected by JavaScript are not covered. The article's $0.002-per-page price is a provider claim, not a verified measurement.

## References

- [Original article: 403 is not a broken link](https://dev.to/michael1980/403-is-not-a-broken-link-how-to-sort-a-link-report-so-people-trust-it-fff)
- [Broken Link Checker on Apify](https://apify.com/michael80/broken-link-checker)
