---
title: Fixing 404 on Refresh/Deep Links for SPAs on Vercel and Netlify
diataxis: How-to Guide
domain: cloud-infrastructure
topic: cdn-static-hosting
source: Relia blog via DEV.to Tech News
source_url: https://dev.to/try_relia/404-on-page-refresh-after-deploy-vite-vercel-netlify-4c21
date: 2026-12-20
keywords:
- knowledge-base
- cdn-static-hosting
- cloud-infrastructure
- how-to
---
# Fixing 404 on Refresh/Deep Links for SPAs on Vercel and Netlify

Symptom: a Vite/CRA/Lovable/Bolt-built React app works when you click links, but refreshing a deep route (or pasting the URL in a new tab) returns 404. Cause: the build produces **one real file, `index.html`** — React Router/TanStack Router changes the URL client-side, but a refresh asks the *server* for `/dashboard`, which has never existed on disk. The dev server never shows this bug because `vite dev` already falls back to `index.html`.

## Step 1: Confirm it's a refresh problem, not a missing build

Open the site, navigate to a deep route, press refresh; also paste the deep URL in a new tab. Home page OK + deep route 404 = this bug. If even `/` fails, the host is publishing the wrong output folder (Vite builds to `dist`, CRA to `build`). A blank page with a MIME-type console error is a different bug (HTML served as JS — see Step 6).

## Step 2: Vercel — add a rewrite in `vercel.json`

At the root of the folder Vercel builds:

```json
{
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
}
```

Vercel checks the filesystem first, so real assets like `/assets/index-abc123.js` still serve directly. **Monorepo gotcha:** the file must sit in the app folder set as the project's Root Directory, not necessarily the repo root — a `vercel.json` in the wrong folder is silently ignored, the #1 reason the fix "didn't work". Next.js apps don't need this (its own server handles routing).

## Step 3: Netlify — `_redirects` (or `netlify.toml`)

Put a plain-text `public/_redirects` so Vite copies it into `dist`:

```
/*  /index.html  200
```

The **`200` matters** — it makes it a rewrite (URL unchanged, router reads it). A 301/302 would bounce users to `/` and lose the route. Equivalent in `netlify.toml`:

```toml
[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

If Netlify still says "Page not found", the file wasn't in the published folder, or the rule is missing its `200`.

## Step 4: Lovable/Bolt exports

These are plain Vite + React Router projects whose own hosting already handles deep links — the 404 appears the first time you deploy the same code to Vercel/Netlify/a bucket. Add the Step 2 or 3 rule. Two look-alike failures that are actually env config: Supabase URL/anon key are read **at build time** (set them in the new host's build environment), and the Supabase auth Site URL / redirect URLs must list the new domain. The OAuth callback route is itself a deep link, so it needs the rewrite too.

## Step 5: Base path and router type

Deep link loads but JS 404s → the app is served from a sub-path: set `base` in `vite.config.ts` and the router's `basename` to the same value (e.g. `"/my-app/"`). If you cannot configure rewrites at all (bare storage bucket), fall back to hash routing (`createHashRouter` → `/#/dashboard`, invisible to the server) — works everywhere, uglier URLs.

## Step 6: Make sure missing files still 404

A catch-all rewrite can mask real breakage: if `/assets/old-hash.js` (from a stale deploy) returns `200 text/html`, you get the "MIME type text/html" blank page and failed dynamic imports after deploys. Test it:

```bash
curl -I https://your-app.example.com/assets/does-not-exist.js
# expect 404, NOT 200 with content-type: text/html
```

Both hosts above behave correctly with the exact rules shown; narrow any broader rule you wrote yourself.

## Step 7: Regression test after every deploy

Load three URLs directly in a fresh tab, on the **production** URL (preview and production can use different config):

1. a deep route,
2. a parameterized route (`/orders/123`),
3. your auth callback route.

These are also the URLs an external uptime check should cover — a missing rewrite is otherwise silent: the build is green and the home page loads fine.

## References

- Original guide: [404 on Page Refresh After Deploy (Vite, Vercel, Netlify)](https://dev.to/try_relia/404-on-page-refresh-after-deploy-vite-vercel-netlify-4c21)
- Vercel rewrites behaviour and the wrong-folder pitfall: [Vercel community discussion #261](https://github.com/vercel/community/discussions/261)
- Netlify redirects/rewrites docs: [docs.netlify.com](https://docs.netlify.com/manage/routing/redirects/rewrites-proxies/)
- Related KB notes: [[howto-self-host-vector-map-tiles-protomaps-pmtiles]]
