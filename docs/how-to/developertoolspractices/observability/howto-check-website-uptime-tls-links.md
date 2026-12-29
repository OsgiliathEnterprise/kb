---
title: Check Website Uptime, TLS Expiry, and Critical Links
diataxis: How-to Guide
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/wakil18/the-3-silent-failures-that-embarrass-freelancers-downtime-expired-ssl-broken-links-dhn
date: '2026-12-29'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- how-to
---
# Check Website Uptime, TLS Expiry, and Critical Links

Three scheduled checks catch common silent failures for small websites: the homepage is unavailable, the TLS certificate is near expiry, or a critical link returns 404.

## 1. Check availability from outside the local network

```bash
curl -IL https://example.com
```

Treat a 200 response after following redirects as healthy. A 500, 502, or 503 indicates an active error. A timeout may implicate hosting or DNS rather than the application. Confirm the failure from another network before investigating local causes, then check recent deploys, plugin updates, DNS changes, billing, and partial deployments.

## 2. Inspect the certificate expiry date

```bash
openssl s_client -servername example.com -connect example.com:443 \
  </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

Set reminders well before the expiry date and verify that automatic renewal actually succeeds. Renewal can fail quietly when domain validation or payment details change.

## 3. Check the links that matter

After a redesign or migration, manually exercise the main navigation, hero call-to-action, and footer. Give special attention to contact, pricing, booking, and checkout links. A single broken booking or payment link can cause a direct business loss even while the homepage remains available.

## Turn the checks into alerts

Run the checks on a schedule from a location outside the site's own network and send failures to a webhook such as Slack or Discord. Record the check location and expected response so an alert has enough context for diagnosis.

Manual checks have limits: one check location cannot prove availability from every region, a homepage-only link check does not crawl the whole site, and a non-rendering HTTP check does not validate JavaScript behavior. Use deeper crawling, multi-region checks, or browser rendering when those blind spots matter.

## References

- [Original article: Three silent website failures](https://dev.to/wakil18/the-3-silent-failures-that-embarrass-freelancers-downtime-expired-ssl-broken-links-dhn)
- [Related: scheduled jobs must report outcomes, not just success](../../../explanations/developertoolspractices/observability/explanation-silent-job-failure-success-signals-vs-outcome-checks.md)
