---
title: EFF Just the Links rewrites search URLs
diataxis: Explanation
domain: security-privacy
topic: web-security
source: Developpez
source_url: https://web.developpez.com/actu/390430/La-nouvelle-extension-de-navigateur-de-l-EFF-Just-the-Links-reduit-Google-et-Bing-a-uniquement-les-liens-une-astuce-qui-supprime-les-resumes-generes-par-l-IA-tout-en-conservant-les-outils-utiles/
date: '2026-12-24'
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# EFF Just the Links rewrites search URLs

EFF's Just the Links browser extension removes AI-generated summaries from Google and Bing search results by changing the search URL before results load, rather than hiding an element after the page appears. The extension is open source under GPLv3 and the reported processing is local to the browser.

The two search providers use different parameters:

- Google: `tbs=1` — EFF describes this as a user-discovered workaround, not an explicit opt-out mechanism.
- Bing: `noAI=1` — the explicit parameter used to suppress AI Overviews.

The option is enabled by default and can be switched off to reload the normal results page. The extension supports Chrome, Firefox, Edge, Safari, Brave, and Vivaldi, including Firefox on Android and Safari on iOS/iPadOS; Safari requires additional permission steps.

This is not a universal AI-content blocker. It targets the summary panels at the top of results, while AI-generated material elsewhere on a page or on individual websites can remain. EFF's FAQ says processing is on-device and no search history or other information is collected or shared; access to Google and Bing is needed to rewrite requests, not to collect data. In private or incognito profiles, Google may initially show CAPTCHAs or limited results. Safari requires enabling the extension and granting Google and Bing access in Safari Extensions Settings. The tool only hides AI Overviews; it does not remove AI-generated results elsewhere.

The resulting URL shapes are illustrative:

```text
Google: https://www.google.com/search?q=QUERY&tbs=1
Bing:   https://www.bing.com/search?q=QUERY&noAI=1
```

## References

- [Developpez coverage of EFF Just the Links](https://web.developpez.com/actu/390430/La-nouvelle-extension-de-navigateur-de-l-EFF-Just-the-Links-reduit-Google-et-Bing-a-uniquement-les-liens-une-astuce-qui-supprime-les-resumes-generes-par-l-IA-tout-en-conservant-les-outils-utiles/)
- [EFF Just the Links homepage and FAQ](https://www.eff.org/pages/just-links)
- [EFF Just the Links source repository](https://github.com/EFForg/just-the-links)
