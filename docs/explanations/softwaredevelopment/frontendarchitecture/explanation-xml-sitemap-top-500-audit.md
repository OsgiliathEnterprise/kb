---
title: 'XML Sitemap Audit of the Top 500 Domains: HTML Soft-404s and robots.txt'
diataxis: Explanation
domain: software-development
topic: frontend-architecture
source: DEV.to Tech News
source_url: https://dev.to/rankcli/xml-sitemaps-on-the-top-500-sites-how-many-work-and-how-many-answer-with-an-html-page-3551
date: '2026-12-27'
keywords:
- knowledge-base
- frontend-architecture
- software-development
- explanations
---
# XML Sitemap Audit of the Top 500 Domains

A sitemap can exist in name without being usable to a crawler. The source study measured the first 500 domains in Tranco list **ZZ79G**, generated on 2026-12-25, and checked whether requests for `/sitemap.xml` returned XML or an HTML page.

## Method

For each domain, the study requested the home page, `robots.txt`, and `/sitemap.xml`, following redirects. It also tried sitemap URLs named in `robots.txt` and common index fallbacks. A response counted as a sitemap only when it had a 200 status and contained `<urlset` or `<sitemapindex`; HTML content types or HTML doctypes were treated as HTML regardless of status.

Additional checks covered gzip sitemaps, `<loc>` counts, balanced tags, absolute URLs, and `lastmod` values. The crawler used a declared user agent, at most six sites concurrently, one request at a time per site, a 15-second timeout, and a 10 MB read cap.

## Findings

Among the 259 domains that answered with an HTML home page:

- **108 (42%)** returned a 200 sitemap at `/sitemap.xml`.
- **56 (22%)** returned a 200 HTML page instead.
- **84 (32%)** returned 404.
- Across all places checked, **155 (60%)** had a sitemap and **153 (59%)** had a usable one.
- **141 (54%)** named at least one sitemap in `robots.txt`.
- Of the 84 domains with 404 at `/sitemap.xml`, **34** had a working sitemap named in `robots.txt`.
- **47 sites (18%)** returned HTML at `/sitemap.xml` and had no sitemap found elsewhere.

The study also found that 174 of the original 500 domains gave no HTTP answer to its initial requests; the percentages above use the 259 domains that served a home page.

![Sitemap audit flow](xml-sitemap-audit-flow.svg)

## Why status-only checks fail

Single-page apps often have catch-all rewrite rules that return `index.html` for every path. A request for `/sitemap.xml` can therefore produce a 200 HTML app shell or home page. That is a soft failure: a crawler reads the body, finds no XML, and gets no URLs.

The practical checks are:

1. Inspect the response body, not just the status code.
2. Return a real sitemap at `/sitemap.xml`, or make unknown paths return 404 instead of redirecting to a 200 page.
3. Add absolute sitemap URLs to `robots.txt`:

   ```text
   Sitemap: https://example.com/sitemap.xml
   ```

4. Use absolute URLs in every `<loc>` element; relative URLs are not valid for the sitemap protocol.
5. Treat repeated `lastmod` values cautiously. On URL lists they may be build times rather than real page modification dates; on indexes they can be legitimate when every child is rebuilt together.

The source's command-line example is:

```bash
npx @rankcli/cli audit -u https://yoursite.com --output json
```

## Caveats

The study used one user agent, one IP address, and one time window. Some sites may serve different content to verified search crawlers. It did not open child sitemaps, checked at most two `robots.txt` sitemap URLs per site, and used a basic XML check rather than a full parser. The Tranco sample also includes CDN, API, tracking, and redirect domains.

## References

- [XML sitemaps on the top 500 sites](https://dev.to/rankcli/xml-sitemaps-on-the-top-500-sites-how-many-work-and-how-many-answer-with-an-html-page-3551)
- [Raw study CSV](https://rankcli.dev/data/sitemap-study-2026-12-27.csv)
- [Sitemap checker](https://rankcli.dev/tools/sitemap-checker)
- [Sitemaps protocol](https://www.sitemaps.org/protocol.html)
