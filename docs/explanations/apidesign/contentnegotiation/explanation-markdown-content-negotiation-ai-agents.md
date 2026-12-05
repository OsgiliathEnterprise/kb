---
title: 'Serving Markdown Beside Your HTML: Content Negotiation for AI Agents'
diataxis: Explanation
domain: api-design
topic: content-negotiation
source: DZone AI/ML
source_url: https://dzone.com/articles/http-markdown-content-negotiation
date: 2026-12-05
keywords:
- knowledge-base
- content-negotiation
- api-design
- explanations
---
# Serving Markdown Beside Your HTML: Content Negotiation for AI Agents

A product page now has two audiences. A browser renders it; an AI agent fetches it, reads the response, and quotes what it finds. The second audience does not need layout, scripts, or tracking pixels — it needs the facts in a form it can lift without reverse-engineering a template. HTTP content negotiation is the mechanism: the same URL serves `text/html` to browsers and `text/markdown` to agents that ask for it.

One measured example from a live directory site: a tool page arrives as **119,486 bytes of HTML**; the same URL with `Accept: text/markdown` returns **5,638 bytes** (~4.7% of the weight), with the fields an assistant asks about already separated into front matter. Both responses come from the same data object in the same request path.

## The request side: parse Accept properly

The naive implementation fails on real clients:

```php
// WRONG: treats "Accept: text/markdown;q=0, text/html" as a markdown request
$wantsMarkdown = str_contains($request->header('Accept', ''), 'text/markdown');
```

A bare substring check treats an **explicit rejection** (`q=0`) as a request. A minimal parser that handles only the media range you care about:

```php
function acceptsMarkdown(string $accept): bool
{
    foreach (explode(',', $accept) as $range) {
        [$type, $params] = array_pad(explode(';', trim($range), 2), 2, '');
        if (strtolower(trim($type)) !== 'text/markdown') {
            continue;
        }
        if (preg_match('/q=([0-9.]+)/i', $params, $m)) {
            return (float) $m[1] > 0;
        }
        return true;
    }
    return false;
}
```

Two rules keep this additive: browsers send `text/html` first and keep getting HTML, and the endpoint never rewrites a request that asks only for `text/html`.

## The response side: `Vary: Accept` or caches erase the negotiation

Without `Vary: Accept`, a shared cache can store the HTML under the URL and serve it to the next agent — or vice versa. The negotiation quietly stops working and no one gets an error.

```
content-type: text/markdown; charset=utf-8
vary: X-Inertia, Accept
cache-control: no-cache, private
```

If you cache both representations, **do not key on the raw `Accept` string** — agents send long lists with different orderings and quality values, so a raw header key creates dozens of cache entries holding two or three distinct bodies. Normalize to the chosen format:

```
page:{id}:format:markdown
page:{id}:format:html
```

## Shape the Markdown, don't strip tags

Tag-stripped HTML reads badly and still forces the model to guess at structure. The useful form starts with front matter and mirrors the page's field order:

```markdown
---
title: The Body Report
description: "The Body Report uses AI and evidence-based formulas to analyze body shape..."
url: https://eliteai.tools/tool/the-body-report
---

# The Body Report

## Summary
...

## Details
- **Pricing:** Freemium
- **Website:** https://yourbodyreport.com
- **Monthly from:** $15
```

Front matter is the cheapest schema most sites will ever ship, and it gives you a place to state the canonical URL — which matters when the Markdown is consumed outside the browser, where relative links and redirects behave differently.

## Test it like an API

Three header checks catch most regressions:

```bash
curl -sI -H 'Accept: text/markdown' "$URL" | grep -i '^content-type: text/markdown'
curl -sI "$URL" | grep -i '^vary:.*accept'
curl -s  -H 'Accept: text/markdown' "$URL" | head -1   # should print ---
```

Add a fourth check for the **size ratio**, because a renderer that starts leaking the whole layout passes all three of the above:

```bash
html=$(curl -s "$URL" | wc -c)
md=$(curl -s -H 'Accept: text/markdown' "$URL" | wc -c)
echo "$md / $html" | bc -l   # ~0.047 in the measured case; a jump toward 1.0 = HTML leak
```

## Discovery: `llms.txt`

If the site documents its agent surface, add an `llms.txt` that names the URL patterns (e.g. `/tool/{slug}`, `/category/{slug}`) and says which one answers which kind of question. The emerging llms.txt v2 spec also supports `rel='alternate' type='text/markdown'` links so agents can discover the Markdown version from the HTML page itself. Content negotiation optimizes *how* content is served; `llms.txt` helps agents find *what* to fetch.

## What negotiation does not fix

- **Completeness:** a page with no pricing field has nothing for an assistant to quote in either format. The Markdown surface made missing data visible; it did not create it.
- **Freshness:** HTML and Markdown diverge the moment one renderer changes and the other does not. Generate both from the same object in the same request path, or run a scheduled diff between the two outputs on a sample of pages — cheaper than discovering drift through a wrong answer quoted back to you.

## Rollout checklist

1. Ship the route behind the same middleware and authentication as the HTML page.
2. Add `Vary: Accept` at the response layer, not in one controller, so new endpoints cannot forget it.
3. Normalize the format in the cache key.
4. Keep the Markdown renderer next to the HTML template — the two views get edited together.

The whole change is two routes, one data object, a `Vary` header, and a cache key. The payoff is a surface you can test with curl, and a page that answers an assistant with fields instead of a template.

## References

- [DZone: Content Negotiation for AI Agents — Serving Markdown Beside Your HTML](https://dzone.com/articles/http-markdown-content-negotiation) — original source
- Cross-referenced against multiple 2026 sources on agent-facing documentation (Accept q-values, 406 handling, `Vary: Accept`, llms.txt v2 with `rel='alternate' type='text/markdown'`)
