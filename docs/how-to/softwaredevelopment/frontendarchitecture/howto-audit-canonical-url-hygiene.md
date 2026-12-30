---
title: Audit and Fix Duplicate Canonical URLs Across Hosts and /index.html
diataxis: How-to Guide
domain: software-development
topic: frontend-architecture
source: DEV.to Tech News
source_url: https://dev.to/designden_solutions_89070/44-urls-serve-21-pages-a-canonical-and-url-hygiene-audit-of-our-own-site-494p
date: '2026-12-29'
keywords:
- knowledge-base
- frontend-architecture
- software-development
- how-to
---
# Audit and Fix Duplicate Canonical URLs Across Hosts and /index.html

## Source finding

The source audit found 44 distinct HTTPS URLs returning HTTP 200 for 21 pages: 21 canonical URLs and 23 duplicates. The bare apex host served the same pages directly, `/index.html` was a second home-page URL on both hosts, and 45 internal anchors linked to that non-canonical home-page shape. Canonical tags were clean, but canonical tags are consolidation hints rather than redirects.

![Canonical URL redirect audit](canonical-url-redirect-audit.svg)

## Audit procedure

1. **Enumerate URL families, not just sitemap pages.** Test the canonical host, bare apex, plain HTTP, `/index.html`, and a small set of spelling variants.
2. **Record every redirect hop.** A status-only check misses apex-to-apex HTTPS redirects that still land on a duplicate.
3. **Compare response bodies and declared signals.** Check the canonical link, `og:url`, robots meta, `X-Robots-Tag`, and internal anchors. Use a real HTML parser in a build pipeline rather than relying only on regex.
4. **Identify the layer that answers HTTPS GETs.** In the source incident, response headers indicated nginx for some requests and Apache for others; an existing `.htaccess` had no effect on the layer actually serving the page.
5. **Add deployment assertions.** Verify apex-to-www 301s, `/index.html` to `/` 301s, and the absence of `href="index.html"` in built HTML.

## Terminal probe

```bash
for host in www.example.com example.com; do
  curl -s -o /dev/null -w "$host  %{http_code}  ->  %{redirect_url}\n" \
    "https://$host/about.html"
done
```

A bare-host `200` with an empty `redirect_url` means that host is serving a second copy. A `301` to the canonical host is the desired behavior.

## Fix at the actual serving layer

For nginx, use a dedicated apex server block; do not apply this redirect to the canonical `www` server block:

```nginx
server {
    server_name example.com;
    return 301 https://www.example.com$request_uri;
}
```

For Apache, the source's host and plain-HTTP rules can be adapted with the site's real domain:

```apache
<IfModule mod_rewrite.c>
  RewriteEngine On

  # Plain HTTP -> HTTPS + www, preserving path and query.
  RewriteCond %{HTTPS} !=on
  RewriteCond %{HTTP:X-Forwarded-Proto} !https
  RewriteRule ^(.*)$ https://www.example.com/$1 [R=301,L]

  # Bare domain -> www.
  RewriteCond %{HTTP_HOST} ^example\.com$ [NC]
  RewriteRule ^(.*)$ https://www.example.com/$1 [R=301,L]
</IfModule>
```

For `/index.html` on Apache, the source proposes:

```apache
RewriteCond %{THE_REQUEST} \s/+index\.html[\s?] [NC]
RewriteRule ^index\.html$ / [R=301,L]
```

Test these rules in staging. If nginx answers HTTPS requests first, editing `.htaccess` will not fix the live behavior.

## Internal links and scope

- Change internal home links from `href="index.html"` to `href="/"` so the site stops creating non-canonical URLs itself.
- Leave strict 404 behavior for paths such as `/about`, `/ABOUT.HTML`, and `/about.html/` alone unless a separate normalization policy is intended.
- The source's 44-URL count covers specific URL families; it is not an exhaustive claim about every possible path variant. It also does not prove search-engine indexing or ranking outcomes.

## References

- [DEV.to source article: canonical and URL-hygiene audit](https://dev.to/designden_solutions_89070/44-urls-serve-21-pages-a-canonical-and-url-hygiene-audit-of-our-own-site-494p)
- [nginx documentation: `return` directive](https://nginx.org/en/docs/http/ngx_http_core_module.html#return)
