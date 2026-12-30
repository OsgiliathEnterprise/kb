---
title: 'Audit AI Search Crawlability: Soft 404s, robots.txt, WAF, and JSON-LD'
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/indexlint/we-audited-50-live-saas-devtools-e-commerce-sites-for-ai-search-crawlability-heres-what-2ddf
date: '2026-12-30'
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# Audit AI Search Crawlability: Soft 404s, robots.txt, WAF, and JSON-LD

Use this checklist when a site is not being fetched or cited by AI search systems. The source article reports a 23-point audit of 50 sites plus 350+ additional crawls; its cohort metrics are source-reported and were not independently reproduced here.

![Four production checks for AI search crawling](howto-audit-ai-search-crawlability.svg)

## 1. Check `/llms.txt` status and content type

`/llms.txt` is a project-specific convention, not a requirement imposed by RFC 9309. A SPA catch-all route can return the HTML shell with HTTP 200, which looks successful to a status-only check but is not Markdown.

```bash
curl -sI https://yourdomain.com/llms.txt | grep -iE 'http/|content-type'
```

A valid response should have the intended status and a Markdown or text content type, not `text/html`. If the file is intentionally absent, return a real `404` rather than a soft 404.

For a Next.js App Router route, the source article uses this pattern:

```ts
export const dynamic = "force-static";

const LLMS_TXT = `# Acme Cloud

> Concise, factual summary of the product.

## Core Documentation
- [Quickstart](https://example.com/docs/quickstart)
- [API Reference](https://example.com/docs/api)
`;

export function GET() {
  return new Response(LLMS_TXT, {
    status: 200,
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      "Cache-Control": "public, max-age=3600, s-maxage=86400",
    },
  });
}
```

Alternatively, put a real static file at `public/llms.txt` so the edge serves it before the SPA fallback.

## 2. Audit `robots.txt` as groups, not as a single blocklist

RFC 9309 defines user-agent groups, case-insensitive product-token matching, and the most-specific path match. It does not define which AI bots are “training” or “search” bots; that separation comes from crawler operators and the source article.

The article distinguishes live retrieval bots such as `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, and `Claude-SearchBot` from training crawlers such as `GPTBot`, `ClaudeBot`, and `CCBot`. Check both the file and response headers:

```text
User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: CCBot
Disallow: /

Sitemap: https://yourdomain.com/sitemap.xml
```

Also inspect `X-Robots-Tag` and meta robots directives. Remember that `robots.txt` is a crawling policy, not access authorization; untrusted clients may ignore it.

## 3. Test edge WAF responses and cold latency

A permissive `robots.txt` does not prevent Cloudflare, Akamai, or AWS WAF from rejecting a non-browser fetch. Inspect 403/429 logs for relevant user agents and published crawler IP ranges, then test from outside a corporate VPN:

```bash
curl -w '\nHTTP: %{http_code} | TTFB: %{time_starttransfer}s | Total: %{time_total}s\n' \
  -o /dev/null -s https://yourdomain.com/
```

The source article reports 20 of 70 commercial domains returning WAF challenges and 84% of its 50 benchmark domains exceeding 800 ms cold TTFB. Treat those as cohort observations, not universal thresholds. Cache anonymous public HTML at the edge where appropriate and measure the actual crawler path.

## 4. Validate server-rendered JSON-LD relationships

Check that `Organization`, `WebSite`, and `SoftwareApplication` or `Product` entities are connected with `@id` references in one `@graph`, and that the markup is present in the initial HTML rather than injected only after client hydration.

The article reports that 57% of its e-commerce cohort had no homepage JSON-LD. Use a schema validator and inspect the raw HTML response; a browser-only render can hide the problem.

## Verification and limits

- The original article and RFC 9309 were retrieved successfully.
- The three supplementary web searches returned no results, so no additional search-derived claims are included.
- The Next.js snippet and curl commands were not executed against a live site in this run.
- Related existing guidance: [[howto-robots-txt-ai-crawler-blocklist]] and [[explanation-cloudflare-disallow-ai-training-mixed-use-crawlers]].

## References

- [Indexlint: AI search crawlability audit](https://dev.to/indexlint/we-audited-50-live-saas-devtools-e-commerce-sites-for-ai-search-crawlability-heres-what-2ddf)
- [RFC Editor: RFC 9309, Robots Exclusion Protocol](https://www.rfc-editor.org/rfc/rfc9309)
- [Indexlint benchmark dataset](https://indexlint.com/benchmark)
