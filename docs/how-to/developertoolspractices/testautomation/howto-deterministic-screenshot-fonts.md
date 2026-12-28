---
title: Make Screenshot Tests Deterministic Across Font Loading and Platforms
diataxis: How-to Guide
domain: developer-tools-practices
topic: test-automation
source: DEV.to Tech News
source_url: https://dev.to/fonthubs/your-visual-tests-keep-failing-because-of-fonts-making-screenshot-tests-deterministic-1aj3
date: 2026-12-28
keywords:
- knowledge-base
- test-automation
- developer-tools-practices
- how-to
---
# Deterministic screenshot tests

Text-shaped screenshot diffs often come from fallback fonts, fonts that have not finished loading, or baselines created on a different OS and browser.

## 1. Choose a font policy

- Pin and self-host the exact production font files, and update baselines when the font version changes.
- Or force one known family in the test environment only. This sacrifices real-typography coverage but removes machine-dependent fallback behavior.

Do not mix a real font locally with a fallback font in CI.

## 2. Synchronize on font loading, not sleep

```js
await page.evaluate(async () => {
  await document.fonts.ready;
});
await page.screenshot({ path: "home.png" });
```

`document.fonts.ready` covers fonts requested by the page. It does not guarantee that every weight used later in a modal or below the fold has been requested. Explicitly request needed styles:

```js
await page.evaluate(() => document.fonts.load('700 16px Inter'));
const loaded = await page.evaluate(() =>
  document.fonts.check('700 16px Inter')
);
```

If the check returns false, fail the test instead of saving a fallback-font baseline. Also inspect network logs for font 404s.

## 3. Pin the baseline environment

Generate and compare baselines in one pinned CI container and OS/browser version. Hinting, antialiasing, subpixel rendering, and browser versions can all change pixels even with identical font files. Use separate labeled baseline sets if you intentionally support platforms with different rendering.

## Checklist

1. Did the intended font and weight actually load?
2. Was the screenshot taken after `document.fonts.ready`?
3. Are OS and browser versions pinned?
4. Did a font file or subset change without a baseline update?
5. Is unsupported text triggering a fallback with different widths?

Masking dates, names, and other dynamic text can reduce noise, but do not mask a real fallback-layout regression.

## References

- [Original procedure](https://dev.to/fonthubs/your-visual-tests-keep-failing-because-of-fonts-making-screenshot-tests-deterministic-1aj3)
- [MDN: FontFaceSet.ready](https://developer.mozilla.org/en-US/docs/Web/API/FontFaceSet/ready)
- [MDN: FontFaceSet.check](https://developer.mozilla.org/en-US/docs/Web/API/FontFaceSet/check)
