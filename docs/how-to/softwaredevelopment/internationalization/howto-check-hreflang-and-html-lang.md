---
title: Check hreflang and html lang on translated pages
diataxis: How-to Guide
domain: software-development
topic: internationalization
source: DEV.to Tech News
source_url: https://dev.to/posting-dude/your-translated-page-might-still-say-langen-heres-a-python-check-for-hreflang-and-html-lang-2oo
date: '2026-12-27'
keywords:
- knowledge-base
- internationalization
- software-development
- how-to
---
# Check hreflang and html lang on translated pages

A translated page can have correct hreflang annotations while its root language attribute still says English. The two attributes serve different consumers: hreflang describes alternate URLs to search engines, while `lang` tells software such as screen readers, hyphenation tools, and browser translation which language the content uses. Google determines page language from visible content rather than relying on either attribute.

## Procedure

1. **Fetch the starting page without following redirects.** Record the HTTP status and `Location` header so redirects are visible instead of being hidden.
2. **Read alternate-language declarations in all supported locations.** Check HTML link elements and the HTTP `Link` header; Google treats HTML, HTTP headers, and sitemaps as equivalent declaration methods. A view-source-only check misses header-only annotations.
3. **Normalize URLs before comparing them.** Use absolute URLs with the intended scheme and host. Require every version to list itself and every other version, and require reciprocal links between pages.
4. **Fetch each alternate and validate the response.** Require a direct 200 response, a return link to the starting page, and a root `lang` value whose language subtag matches the hreflang code. Treat `x-default` separately because it is a fallback rather than a language version.
5. **Run the check on both a homepage and a deep page.** Language metadata can drift between templates or routes. Set `lang` from the active locale in the root layout rather than leaving a literal value in a shared template.
6. **Avoid automatic language redirects.** Offer a language switcher or banner instead; Googlebot usually crawls without an `Accept-Language` header, so redirect-based language selection can hide versions from crawling.

The source article provides a standard-library Python script named `hreflang_check.py`. Run it as follows:

```sh
python3 hreflang_check.py https://yoursite.com/
python3 hreflang_check.py https://yoursite.com/pricing
```

The script uses no JavaScript execution, so it inspects the server-rendered HTML. If a framework sets `lang` only after hydration, the checker sees the server value rather than the final browser DOM.

## Source-reported audit results

The author's December 24 sample found 15 wrong-language pages among 268 non-English alternates (5.6%), and 12 redirects among 300 alternate URLs (4.0%). It also found 56 sites declaring hreflang only through the HTTP `Link` header. These figures describe that sample and were not independently reproduced for this note.

## Related KB notes

- [UTF-8 Mojibake in Game Localization](../../../explanations/softwaredevelopment/internationalization/explanation-utf8-mojibake-detection-localization.md) covers encoding failures that structural translation checks can miss.
- [Prerender Vite/React SPA for Firebase Hosting](../frontendarchitecture/howto-prerender-vite-react-spa-firebase-hosting.md) includes a reciprocal-hreflang build gate.

## References

- [DEV.to: Python check for hreflang and html lang](https://dev.to/posting-dude/your-translated-page-might-still-say-langen-heres-a-python-check-for-hreflang-and-html-lang-2oo)
- [Google Search Central: Localized Versions of your Pages](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Google Search Central: Managing Multi-Regional and Multilingual Sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites)
- [W3C: Declaring language in HTML](https://www.w3.org/International/questions/qa-html-language-declarations)
