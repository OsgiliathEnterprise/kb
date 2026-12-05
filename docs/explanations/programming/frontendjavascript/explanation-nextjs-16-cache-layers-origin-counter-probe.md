---
title: Distinguishing Next.js 16 Cache Layers with Response Headers and Origin Request
  Counts
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/hirodeath/distinguishing-nextjs-16-caches-with-responses-and-origin-request-counts-33nf
date: 2026-12-05
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Distinguishing Next.js 16 Cache Layers with Response Headers and Origin Request Counts

When a screen shows the same value after reopening it, *which* cache is responsible? The application might reuse a fetch result within one render, a route's output from build time, or previously fetched route information during client navigation — and going back in the browser may not hit the server at all. This note explains how an experiment on Next.js 16 mapped the four traditional cache names to *observable* behavior by stamping sequence numbers at the data origin.

## The setup that makes the observation valid

The experiment ran with a deliberately fixed configuration (September 2026):

- **Next.js 16.3.4** on **Node.js 24.15.0**, built with `next build --webpack` and served with `next start`
- App Router with **`cacheComponents: false`** — i.e., the *previous* caching model, documented in the [Caching (Previous Model) guide](https://nextjs.org/docs/app/guides/caching-without-cache-components). The observations do **not** establish behavior when Cache Components is enabled.
- React 19.2.5 as a dependency; Next.js bundled `19.3.0-canary-cbb046ab-20260731` for App Router's React/React DOM implementation
- No React Compiler, no CDN caching, no ordinary HTTP caching, no origin-side caching — those layers are excluded by design

Each run built from an **empty `.next` directory** to avoid a stale Data Cache. The origin server was already running during the build so build-time requests were recorded, and its counters were *not* reset afterward (resetting would make counts inconsistent with results already stored in a cache).

## The four cache names, mapped to observable reuse

The traditional names describe different cached objects with different lifetimes:

| Name | What the experiment distinguishes |
| --- | --- |
| **Request Memoization** | Deduplicating identical fetches *during one React render* |
| **Data Cache** | Reusing fetched data *across separate HTTP requests* |
| **Full Route Cache** | Reusing route output produced during a build or other prerendering |
| **Router Cache** | Reusing previously fetched route information *during client navigation* |

This is not a claim that the system has exactly four caches — only that these four names map to four distinguishable reuse behaviors.

## The probe: make the origin count its requests

A local HTTP server keeps a counter per path. The first request returns `{"key":"memo","count":1}`; each later request reaching the same path increments it. Different experiment cases use different paths so their counters stay independent. Next.js uses one shared fetch function, so all probes go through it:

```js
export async function readProbe(key, cache) {
  const response = await fetch(`${process.env.ARTICLE_ORIGIN}/${key}`, { cache });
  if (!response.ok) throw new Error(`Probe status ${response.status}`);
  return response.json();
}
```

The tested condition is always **two GET calls with the same URL and options from a React Server Component** — no authentication, POST, or AbortSignal.

## Separating one render from the next request

`connection()` (from `next/server`) makes work happen at *request time*, separating it from prerendering the whole route:

```js
import { connection } from 'next/server';
import { readProbe } from '../../../lib/probe';

export default async function Page() {
  await connection();
  const values = await Promise.all([readProbe('memo', 'no-store'), readProbe('memo', 'no-store')]);
  return <pre id="result">{JSON.stringify(values)}</pre>;
}
```

Each route received three direct HTTP GET requests. The counts below are the two returned objects' `count` fields:

| Route configuration | Origin requests during build | Additional origin requests across 3 GETs | Counts in each response |
| --- | --- | --- | --- |
| `connection()` + `no-store` | 0 | 3 | `[1,1]`, `[2,2]`, `[3,3]` |
| `connection()` + `force-cache` | 0 | 1 | `[1,1]`, `[1,1]`, `[1,1]` |
| No `connection()` + `force-cache` | 1 | 0 | `[1,1]`, `[1,1]`, `[1,1]` |

Three findings fall out of this table:

1. **Request memoization is real even with `no-store`.** Both values within a single response carried the same count — only one origin request happened per render. The count increased on the *next* HTTP request.
2. **`force-cache` reuses across requests via the Data Cache** while the route stays classified as *dynamic*. Dynamic rendering therefore does **not** imply that every data fetch returns new data.
3. **Without `connection()`, the route was prerendered at build time** (the one origin request happened during the build) — Full Route Cache territory.

## Response headers alone are not enough

All three responses from `next start` for the prerendered route carried **`x-nextjs-cache: HIT`**. The two dynamic routes had *no such header* — even though the `force-cache` data route demonstrably reused its fetched result. Two corollaries:

- An **absent** `x-nextjs-cache` header does not show that the Data Cache was unused.
- An **unchanged** origin count does not prove Full Route Cache is responsible (it could be memoization or the Data Cache).

The diagnosis requires combining **build classification + response headers + origin counts**. No single signal is sufficient.

## Browser back navigation is a different operation

The navigation route performs one fetch with `connection()` + `no-store`; Playwright drives its links with `prefetch` disabled:

| Operation | Displayed count | Cumulative origin requests |
| --- | --- | --- |
| Open the route directly | 1 | 1 |
| Follow a Link to Home, then **go back** | 1 | 1 |
| `router.refresh()` | 2 | 2 |
| Go Home, then follow a Link to the route again | 3 | 3 |

Going back did **not** increase the origin count (Router Cache), while a fresh Link navigation to the same URL did. Describing this as "the second visit is cached" erases the difference between operations — and that distinction is exactly what you need when diagnosing stale values. `router.refresh()` produced a new value here because the route used `no-store`; the [useRouter docs](https://nextjs.org/docs/app/api-reference/functions/use-router) state refresh does not invalidate server-side caches, so this result does not imply refreshing a `force-cache` screen always yields new data.

## The diagnostic workflow

When a real screen shows an old value:

1. Record whether the operation **repeats work within one render**, **makes another HTTP request**, or **goes back in the browser** — these are three different questions.
2. Keep that condition fixed while observing the origin (a per-path counter is enough).
3. Only then decide where to add `no-store` or `router.refresh()` — sprinkling them everywhere without knowing which layer served the value just moves the mystery.

The experiment's runner stores build logs, responses, and origin counts separately, which is what makes each row of the tables above attributable to a cause. (Browser checks used HeadlessChrome 152.0.0.0 and Playwright CLI 0.1.19; no external API or production data was involved.)

## Known limits of the observation

The experiment did **not** test TTL expiration, revalidation, or sharing across multiple servers. It sent closely spaced requests to a single Node process. Treat the tables as a map of the four layers' *mechanisms*, not as timing guarantees.

![Next.js 16 cache layers diagram](./explanation-nextjs-16-cache-layers-origin-counter-probe.svg)

## References

- [Distinguishing Next.js 16 caches with responses and origin request counts (DEV.to, hirodeath, Sep 2026)](https://dev.to/hirodeath/distinguishing-nextjs-16-caches-with-responses-and-origin-request-counts-33nf)
- [Next.js docs: Caching (Previous Model)](https://nextjs.org/docs/app/guides/caching-without-cache-components)
- [Next.js docs: connection()](https://nextjs.org/docs/app/api-reference/functions/connection)
- [Next.js docs: useRouter](https://nextjs.org/docs/app/api-reference/functions/use-router)
- [Experiment and runner source (GitHub, takahiro-saeki/articles)](https://github.com/takahiro-saeki/articles/blob/codex/article-stock-2026-09/experiments/article-stock-2026-09/run-next-batch07.py)
