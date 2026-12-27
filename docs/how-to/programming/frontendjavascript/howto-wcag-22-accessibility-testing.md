---
title: How to check website accessibility with WCAG 2.2 tools and manual tests
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/ordergroup/how-to-check-website-accessibility-wcag-22-tools-manual-tests-and-when-you-need-an-audit-4ing
date: '2026-12-27'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# How to check website accessibility with WCAG 2.2 tools and manual tests

Use three layers: automated scanning on representative pages, a manual keyboard/zoom/screen-reader test, and an expert audit when you need evidence of WCAG 2.2 AA conformance. A clean automated scan is not a conformance claim.

## 1. Run automated tools on representative pages

Scan at least the home page, a form, and one content template.

| Tool | Useful for | Important limit |
|---|---|---|
| WAVE | Visual review of findings on the page | Uses its own engine; automated rules only |
| axe DevTools | Browser scans using axe-core | Free version is automated only |
| Lighthouse | Weighted automated accessibility score | Manual criteria are not part of the score |
| Accessibility Insights | Guided checks using axe-core | Shares engine findings with axe and Lighthouse |
| WebAIM Contrast Checker | One text/background color pair | Not a page-wide scan |

Running Lighthouse, axe DevTools, and Accessibility Insights together can produce largely overlapping results because they share axe-core. Automated tools cannot judge whether alternative text is meaningful or whether focus order and error messages make sense.

## 2. Perform a 10-minute manual test

1. **Keyboard:** use Tab and Shift+Tab. Every link, field, and button should be reachable in a logical order with visible focus. A skip link should reach the main content, and Escape should close dialogs and menus.
2. **Zoom and reflow:** at 200% zoom nothing should be lost or stop working. At 320 CSS pixels wide, content should reflow without two-directional scrolling.
3. **Text spacing:** force line height to at least 1.5 times font size, paragraph spacing to 2, letter spacing to 0.12, and word spacing to 0.16. Nothing should be cut off or overlap.
4. **WCAG 2.2 AA checks:** focus must not be entirely hidden behind other content (2.4.11); dragging actions need a non-dragging alternative (2.5.7); touch targets must be at least 24 by 24 CSS pixels (2.5.8).
5. **Screen reader:** use NVDA on Windows or VoiceOver on macOS. Check headings, landmarks, lists, tables, form labels, button names, and states. Test iOS/VoiceOver and Android/TalkBack separately because gestures differ.
6. **Motion and media:** verify `prefers-reduced-motion` is respected and videos have captions.

## 3. Get an expert audit when evidence is required

Use an expert audit when you must demonstrate WCAG conformance, when legal or procurement requirements demand it, or when manual findings cannot be resolved by the team. A useful report covers all 55 A and AA criteria, representative pages and complete user flows, screen readers on each platform, prioritized findings with reproduction steps, and a retest after fixes.

## KB cross-reference

The existing [a11yscope MCP accessibility note](../../developertoolspractices/mcp/howto-accessibility-mcp-server-feedback-loop.md) covers an agent-driven scan/fix/rescan loop. This note fills a different gap: human manual testing and the evidence needed for a conformance audit. Neither a scanner nor an agent loop replaces that human layer.

## References

- [RSS article: WCAG 2.2 tools, manual tests, and audits](https://dev.to/ordergroup/how-to-check-website-accessibility-wcag-22-tools-manual-tests-and-when-you-need-an-audit-4ing)
- [W3C WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/)
- [W3C evaluation-tools list](https://www.w3.org/WAI/test-evaluate/tools/list/)
- [WebAIM contrast checker](https://webaim.org/resources/contrastchecker/)
