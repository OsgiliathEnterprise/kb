---
title: Prerender a Vite + React SPA on Firebase Hosting for SEO Without Migrating
  to Next.js
diataxis: How-to Guide
domain: software-development
topic: frontend-architecture
source: DEV.to Tech News
source_url: https://dev.to/muhammad_sameebaig_73001/how-we-prerendered-a-vite-react-spa-on-firebase-hosting-for-seo-without-migrating-to-nextjs-4063
date: 2026-12-02
keywords:
- knowledge-base
- frontend-architecture
- software-development
- how-to
---
# Prerender a Vite + React SPA on Firebase Hosting for SEO Without Migrating to Next.js

A client-rendered SPA serves one HTML file for every route: one `<title>`, no `<h1>`, no body text. Googlebot renders JavaScript eventually, but Bing's indexing is inconsistent, most AI crawlers fetch raw HTML, and WhatsApp/X/LinkedIn link previews never run your JS. The usual answer is "migrate to Next.js or Astro" — but if the pages you care about (marketing, blog, policies) are static in nature, you can keep the SPA and add a **build-time prerender step** that turns each public route into a real static HTML file. This note is a working procedure from a production Vite + React app on Firebase Hosting.

## Step 1 — Wire the build chain

```json
"build": "vite build && npm run prerender",
"build:spa": "vite build",
"prerender": "node scripts/sitemap-lastmod.mjs && node scripts/prerender.mjs"
```

Prerendering runs after `vite build`, against the production bundle (important later for lazy-chunk id matching).

## Step 2 — The Playwright prerender script

The core idea (a ~570-line script):

1. Save the untouched shell as `dist/app.html` with `<meta name="robots" content="noindex">`. Private and dynamic routes are served from this later.
2. Start a tiny static server over `dist/` where anything extension-less returns the original shell, like a real SPA host.
3. Read every `<loc>` in `dist/sitemap.xml`. Open each in headless Chromium and wait until the page has an `<h1>`, the title is no longer the shell's title, and no Suspense spinner is showing.
4. Capture the rendered `#root` HTML plus the head tags, and write `dist/<route>.html`.

Two details that make it safe to run on every build:

**Abort all third-party requests** so the prerender can't fire analytics or touch Firebase:

```js
await context.route("**/*", (r) =>
  r.request().url().startsWith(origin) ? r.continue() : r.abort()
);
await context.addInitScript(() => { window.__PRERENDER__ = true; });
```

**Capture head tags explicitly.** If pages set title, meta, canonical, hreflang and JSON-LD from a `useSEO` hook, read those elements back after rendering, delete the template's copies from the shell, and write the rendered set. The hook updates elements in place on the client, so there are no duplicates after hydration. JSON-LD hoisted into `<head>` gets a `data-prerender-head` marker and is removed in `main.tsx` before React mounts, because the page re-creates it itself.

**Escape hatch**: pages whose body depends on App Check and live Firestore data can't be meaningfully prerendered. Declare them in a `HEAD_ONLY_ROUTES` map; they get their own title, description and self-canonical around an empty root — less than a full prerender, but honest and indexable.

## Step 3 — Build gates that fail the build

The part that pays for itself is validation: a prerender that silently produces bad pages is worse than none. After rendering, every route is checked and the script exits non-zero on any failure:

```js
function validate(route, data, shellTitle, seenTitles) {
  const problems = [];
  if (data.h1Count < 1) problems.push("no <h1>");
  if (!data.title || data.title === shellTitle) problems.push("title not set by page");
  if (seenTitles.has(data.title)) problems.push("duplicate title");
  const expected = route === "/" ? `${SITE}/` : `${SITE}${route}`;
  if (data.canonicalResolved !== expected) problems.push("canonical mismatch");
  if (/noindex/i.test(data.robotS)) problems.push("noindexed but in the sitemap");
  if (data.words < MIN_WORDS) problems.push(`only ${data.words} words`);
  return problems;
}
```

Also add: a client-side redirect check (a sitemap URL that lands on another path should be a 301 or removed from the sitemap), and an hreflang pass — Google ignores one-way hreflang, so require every alternate to be itself prerendered, each page to list itself, and targets to link back. Title/description length only warn; everything else blocks the deploy.

Read public routes straight from `App.tsx` too: a page added to the router but missing from `sitemap.xml` is still prerendered (otherwise it 404s on Firebase) with a warning. A companion script, `sitemap-lastmod.mjs`, rewrites each `<lastmod>` in `dist/sitemap.xml` from the git date the route's page file last changed — keep existing values on shallow clones, so CI checks out with `fetch-depth: 0`.

## Step 4 — Avoid the spinner flash on hydration

Prerendered HTML solves crawling but creates a UX trap: React's `createRoot().render()` replaces the static HTML. If the route component is a `React.lazy` import, the first render suspends and the user sees the full-screen Suspense fallback until the chunk arrives — the page appears, vanishes, and returns.

Fix: swap `lazy` for a thin wrapper that records which route components rendered. During prerender the ids are saved on the root element as `data-lazy`; on the client, the entry preloads exactly those chunks before the first render:

```ts
// src/lib/lazy-page.ts (trimmed)
export function lazy(factory) {
  const id = hash(factory.toString());
  let loaded = null, promise;
  const load = () => (promise ??= factory().then((m) => (loaded = m.default, m)));
  const Lazy = reactLazy(load);
  registry.set(id, { load });
  return function LazyPage(props) {
    markRendered(id); // pushes to window.__LAZY_RENDERED__
    const [Impl] = useState(() => loaded ?? Lazy);
    return createElement(Impl, props);
  };
}

// src/main.tsx (trimmed)
const ids = (container.dataset.lazy || "").split(",").filter(Boolean);
if (ids.length) preloadLazy(ids).then(() => root.render(<App />));
else root.render(<App />);
```

Ids are a hash of the factory's source and the prerender runs against the same production bundle, so they match on both sides. Choose the implementation once per mount with `useState` so the element type never changes under a mounted page. Verify with a negative control: deliberately disabling preload should reproduce the flash.

## Step 5 — Firebase Hosting config

```json
{
  "hosting": {
    "cleanUrls": true,
    "trailingSlash": false,
    "redirects": [
      { "source": "/privacy-policy", "destination": "/privacy", "type": 301 }
    ],
    "rewrites": [
      { "source": "/auction/**", "destination": "/app.html" },
      { "source": "/profile/**", "destination": "/app.html" }
    ]
  }
}
```

- `cleanUrls` serves `blog/x.html` at `/blog/x` and redirects `/x.html` to `/x`; `trailingSlash: false` normalizes `/x/`.
- **Drop the classic SPA catch-all `** -> /index.html` rewrite** — it turns every typo into a "200 OK" soft 404. Without it, unknown URLs fall through to a `404.html` that the prerender also generates (from a probe route rendering the not-found page, checked to have an `<h1>` and `noindex`), served with a real 404 status.
- Dynamic/private routes rewrite to `app.html`, the noindex shell — they work as an app but don't ask to be indexed.
- Legacy URLs are 301s in `redirects`, evaluated server-side, not React Router `Navigate`.
- Cache headers: HTML paths get `max-age=0, must-revalidate` (a deploy never serves a page pointing at a JS chunk that no longer exists); JS/CSS/images/fonts get `max-age=31536000, immutable`.

## Step 6 — Bundling gotchas (manualChunks)

Hand-tuning `manualChunks` in the **object form** to keep heavy libraries (three.js, recharts) off ordinary pages pulled shared helpers (React's `createRoot`, Vite's preload helper, `clsx`, JSX runtime) into the heavy chunks — every page downloaded ~1.3 MB it didn't need. Forcing Firebase's wrapper package into one manual chunk created an **import cycle between chunks** → temporal-dead-zone errors at load time → blank page.

The working version uses the **function form**, assigns only big self-contained libraries, and leaves Firebase to Rollup's automatic splitting:

```js
manualChunks(id) {
  if (id.includes("vite/preload-helper") || id.includes("commonjsHelpers")) return "react-vendor";
  if (!id.includes("node_modules")) return undefined;
  const pkg = /* last node_modules/<pkg> segment of id */;
  if (["react", "react-dom", "scheduler", "clsx", "@babel/runtime"].includes(pkg)) return "react-vendor";
  if (pkg === "three" || pkg === "three-stdlib" || pkg.startsWith("@react-three/")) return "three-vendor";
  if (["recharts", "recharts-scale", "victory-vendor"].includes(pkg)) return "recharts-vendor";
  return undefined;
}
```

The `@babel/runtime` line is a real follow-up fix: one of its helpers landed in `recharts-vendor`, making the homepage's three.js chunk import recharts. If a heavy chunk appears on a page that shouldn't need it, check which tiny shared module Rollup tucked into it. Always load-test a production build (`vite preview`) after touching this — the dev server hides these problems.

## Step 7 — Font subsetting behind a versioned path

Subsetting self-hosted fonts to Latin + symbols cut Inter from ~110 KB to ~26 KB per weight; preloading the three above-the-fold faces plus inlined `@font-face` fixed layout shift on blog pages. The catch: those files were served with one-year `immutable` caching and a CDN kept serving the old large files at the same URLs — you can't purge your way out of `immutable` in users' browsers either. The fix is boring and reliable: **change the URL**. Subset files moved from `/fonts/` to `/fonts/v2/`. Treat the path as the cache key.

## Before you start

- Prerendering a SPA is viable when pages are mostly static. Per-user or live content gets a head-only page or stays an app route
- The build gates matter more than the renderer: fail the build on missing H1s, duplicate titles, wrong canonicals, noindex-in-sitemap
- Keep crawler-facing 404s honest at the hosting layer, not in React
- Verify with raw HTML (`curl`), not just a browser — if it isn't in the response body, many crawlers will never see it

## References

- [How we prerendered a Vite + React SPA on Firebase Hosting for SEO (without migrating to Next.js) — DEV Community](https://dev.to/muhammad_sameebaig_73001/how-we-prerendered-a-vite-react-spa-on-firebase-hosting-for-seo-without-migrating-to-nextjs-4063)
