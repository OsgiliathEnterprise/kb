---
title: How to Optimize SVG Icons for Web Performance
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: HackerNews
source_url: https://dev.to/albert_nahas_cdc8469a6ae8/the-complete-guide-to-svg-icon-optimization-for-web-performance-bbk
date: 2026-12-29
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# How to Optimize SVG Icons for Web Performance

SVG icons are small and crisp, but exports from Figma/Illustrator/Sketch carry metadata, redundant attributes, excess decimal precision, and embedded payloads. Optimize before shipping.

## Manual techniques
1. **Remove metadata and editor artifacts** — `<!-- Generator: Adobe Illustrator ... -->`, `<metadata>`, `<desc>`, `<title>` (keep only what accessibility needs).
2. **Reduce coordinate precision** — `M12.0000001 2.0000002L2.0000001 22.0000003...` → `M12 2L2 22h20L12 2z` (2–3 decimal places is plenty).
3. **Remove unused `id`/`class`/inline `style`** — style simple icons from CSS instead.
4. **Use `currentColor`** — `fill="currentColor"` instead of hardcoded `#000` so icons inherit the CSS color (theming).
5. **Flatten redundant `<g>` nesting** — `<g><g><path/></g></g>` → `<path/>`.

## Automation
```bash
npm install -g svgo
svgo icon.svg                              # single file
svgo -rf ./icons -o ./icons-optimized      # recursive folder → output folder
```
Fine-tune with `svgo.config.mjs` (or `svgo.config.js` using CommonJS). The current plugin ID is `cleanupIds`, not the legacy `cleanupIDs`. For a single SVG, a starting configuration can keep `preset-default` and disable `cleanupIds`:

```js
export default {
  plugins: [
    {
      name: 'preset-default',
      params: {
        overrides: {
          cleanupIds: false, // single-file example
        },
      },
    },
    {
      name: 'convertColors',
      params: { currentColor: true },
    },
  ],
};
```

For multiple optimized SVGs inlined together, do not disable `cleanupIds` as a collision fix: SVGO warns that it can cause clashing IDs. Use `prefixIds` with a stable, unique prefix per SVG, or disable only `cleanupIds` minification when IDs are already unique.

`removeTitle` is optional, not a default accessibility-safe choice: it can remove the accessible name of a meaningful icon, so use it only for decorative icons or when `aria-label`/`aria-describedby` is supplied elsewhere. `removeDimensions` removes the outer `width`/`height`; keep explicit dimensions in HTML/CSS to avoid layout shift. Alternatives: SVGOMG (web GUI), Nano (lightweight CLI), and built-in export optimization in Figma/IcoGenie/IconMoon.

## Icon systems
- **Sprite sheets**: one hidden `<svg>` with `<symbol id="icon-arrow" viewBox="0 0 24 24">...</symbol>` entries, used via `<svg width="24" height="24"><use href="#icon-arrow"/></svg>` — one request, one cache entry. Generate with [svg-sprite](https://github.com/svg-sprite/svg-sprite) or [svgstore](https://github.com/svgstore/svgstore).
- **Inlining / components**: a React component `<svg viewBox="0 0 24 24" fill="currentColor" {...props}>` → zero network requests and working `className`/`aria-label` props; best for frequently-used icons.
- **Icon fonts** (Font Awesome style): only when legacy browser support demands it — SVG wins on accessibility, color control, and sharpness.

## Source-reported measured trade-offs (30-icon page test, Chrome 156, 2026-11-05)

Same 30 Lucide icons served four ways — bytes on one page / first-visit paint on a simulated slow phone. This is one publisher's test, not a universal benchmark: it used one machine and network profile, simulated rather than real phone conditions, and did not test Safari, real phones, or screen readers. Use the ordering as a hypothesis and measure your own pages; exact milliseconds are not portable.

| Method | Bytes (1 page) | First paint | Notes |
|---|---|---|---|
| Inline SVG | 1,932 B | 207 ms | Smallest on one page, but resends icons in every page's HTML (~+1,050 B/page vs sprite at 30 icons) |
| SVG sprite | 2,302 B | 360 ms | Fewest bytes **site-wide** (cached across pages); full unpruned sprite cost 477 ms per repeat visit even from cache |
| Icon font (subset) | 6,790 B | 381 ms | Full font: 312 KB / 1,938 ms — shipping the whole set is the classic mistake |
| `<img>` tags | 7,745 B | 584 ms | Can't take color from CSS; vanished in forced-colors dark mode; worst without explicit width/height (CLS ≈ 0.042) |

Sprite gotchas confirmed by the test:
- **A sprite cannot load cross-origin** — Chrome and Firefox block `<use href="https://cdn/…/sprite.svg#id">` even with CORS headers. Serve from your own origin, or fetch with CORS and inject via JS.
- **Sprites add more real DOM nodes than inline SVG** in Chrome, not fewer.
- Keep presentation attributes (`stroke="currentColor"`, `stroke-width`, `viewBox`) on the **outer** `<svg>`: if the sprite's `<symbol>`s carry no stroke settings, the common `<svg class="icon"><use href="sprite.svg#house"/></svg>` short form renders a solid black shape.
- Layout shift was 0 for every method **once width/height were set** — always size icons.

**Decision rule:** few icons or must paint with first HTML → inline SVG (componentized). Repeated icons across many pages on your own origin → pruned external sprite. Logos/fixed-color artwork → `<img>`. Icon fonts only where a legacy system already depends on them.

## Accessibility + responsive
- Decorative icons: `aria-hidden="true"`. Meaningful ones: `role="img"` + `aria-label` or `<title>`.
- Responsive sizing: `width="1em" height="1em"` with `viewBox` so icons scale with font size.

## Workflow
Editor (Figma/Illustrator/generator) → run through SVGO → review for accessibility/theming → integrate into the build (Webpack/Vite/Gulp plugins) → bundle as sprites or components → test across browsers and devices. Automate in CI/CD so new icons can't regress.

## References
- [The Complete Guide to SVG Icon Optimization for Web Performance (DEV.to)](https://dev.to/albert_nahas_cdc8469a6ae8/the-complete-guide-to-svg-icon-optimization-for-web-performance-bbk)
- [SVGO](https://github.com/svg/svgo) · [SVGO plugin documentation](https://svgo.dev/docs/plugins/) · [cleanupIds](https://svgo.dev/docs/plugins/cleanupIds/) · [prefixIds](https://svgo.dev/docs/plugins/prefixIds/) · [SVGOMG](https://jakearchibald.github.io/svgomg/) · [svg-sprite](https://github.com/svg-sprite/svg-sprite)
- [MDN: SVG `<use>` and same-origin restrictions](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/use)
- [Icon Fonts vs SVG Sprites vs Inline SVG: 30-Icon Page Test (All SVG Icons, 2026-11-05)](https://allsvgicons.com/blog/icon-fonts-vs-svg-sprites-vs-inline-svgs/)
- [A Developer's Guide to SVG Optimization (Cloudinary)](https://cloudinary.com/guides/image-formats/a-developers-guide-to-svg-optimization)
