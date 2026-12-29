---
title: Diagnose a Sitemap That Vanished After Deployment
diataxis: How-to Guide
domain: software-development
topic: frontend-architecture
source: DEV.to Tech News
source_url: https://dev.to/kuttydevil/195-urls-vanished-from-our-sitemap-for-six-hours-and-how-i-found-it-2dl7
date: '2026-12-29'
keywords:
- knowledge-base
- frontend-architecture
- software-development
- how-to
---
# Diagnose a Sitemap That Vanished After Deployment

A sitemap regression can occur while every page still returns HTTP 200. In the source incident, a child sitemap returned 404 and the index served an older version: seven children at `?v=9` instead of the expected eight at `?v=10`. The underlying cause was an older bundle deployed over a newer one, not broken page code.

![Sitemap deployment verification](sitemap-deploy-verification.svg)

## Procedure

1. **Fetch the sitemap as a crawler and inspect more than the status.**

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' \
     https://example.com/sitemap.xml
   ```

   Follow the index and child sitemaps. Check for 404s, HTML instead of XML, the expected number of children, and the expected number of `<loc>` entries.

2. **Compare the deployed version with source.**

   If the worker keeps a constant such as `const SITEMAP_VERSION = "10"`, assert that the production index actually contains `?v=10`. A status-only probe misses this regression.

3. **Inspect deployment history when the content is stale.**

   ```bash
   npx wrangler deployments list
   ```

   Compare deployment timestamps and version IDs with the build you intended to ship. An older deployment after a newer one indicates a rollback, stale worktree, or deployment from a branch behind `HEAD`.

4. **Run fast build and response-level checks before shipping.**

   ```bash
   node --check worker.js
   npx tsc --noEmit
   npx vite build
   ```

   Add a test that boots the actual worker with mocked bindings and asserts the HTML or XML a crawler receives. In the source incident, response-level checks passed 19/19 and 21/21 cases, yet the wrong deployment had already been shipped; the missing gate was comparing the expected version after deployment.

5. **Redeploy the intended `HEAD` and repeat the crawler probe.**

   Confirm that the missing child returns 200, the index has the expected version and children, and all expected URLs are present.

6. **Notify search engines when content returns.**

   Restoring a sitemap does not announce its return. IndexNow lets a site submit changed URLs to participating crawlers. Verify that the IndexNow key file returns 200 to crawlers—not only to your own browser or `curl`—before trusting a submission response.

## Key takeaway

Schedule a crawler-style probe that compares **status, XML body, expected version, and URL count**. This catches discoverability regressions that page availability checks cannot detect.

## References

- [Original article: 195 URLs vanished from the sitemap](https://dev.to/kuttydevil/195-urls-vanished-from-our-sitemap-for-six-hours-and-how-i-found-it-2dl7)
- [IndexNow overview](https://www.indexnow.org/)
- [Related: XML sitemap audit of the top 500 domains](../../../explanations/softwaredevelopment/frontendarchitecture/explanation-xml-sitemap-top-500-audit.md)
