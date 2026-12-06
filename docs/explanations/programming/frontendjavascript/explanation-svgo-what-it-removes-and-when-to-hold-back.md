---
title: What an SVG Optimizer Actually Removes (and When to Tell It Not To)
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/gotoolsonline/what-an-svg-optimizer-actually-removes-and-when-to-tell-it-not-to-3ip1
date: 2026-12-05
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# What an SVG Optimizer Actually Removes (and When to Tell It Not To)

If you export an SVG from Inkscape, Illustrator, or Figma, a good part of the file is stuff the browser never uses to draw it. An optimizer like **SVGO** strips that out. This note covers what actually gets removed and rewritten, and the two cases where you should hold the optimizer back.

*Source caveat: the article is written by the operator of GoToolsOnline, a free in-browser SVG optimizer built on SVGO — the technical content below is standard SVGO behavior, but read it with that disclosure in mind.*

## What gets removed

- **Editor metadata.** Inkscape adds `sodipodi:` and `inkscape:` attributes plus a `<sodipodi:namedview>` element carrying your zoom level and guides. Illustrator adds its own namespaces and a `<metadata>` block. None of it affects rendering.
- **Comments, the XML declaration, and DOCTYPE.** Inline SVG in HTML doesn't need `<?xml version="1.0"?>`, and the DOCTYPE is ignored by browsers.
- **Empty groups and hidden elements.** Layers you emptied or hid still leave `<g>` tags behind — all removable.
- **Default attribute values.** Things like `fill-opacity="1"` or `stroke="none"` on elements where that is already the default.

## What gets rewritten

Path data is where most of the savings usually are:

```xml
<path d="M 10.000000,20.000000 L 30.000000,20.000000 L 30.000000,40.000000 Z" />
```

becomes:

```xml
<path d="M10 20h20v20z"/>
```

Same shape — absolute commands become shorter relative ones where that's smaller, horizontal and vertical lines use `h`/`v`, trailing zeros go. Numbers are also rounded to a precision you choose: **three decimal places is usually invisible on screen**; going lower makes the file smaller but can visibly shift small icons, so compare before and after.

## When to tell it not to

1. **Your CSS or JavaScript targets IDs or classes inside the SVG.** Optimizers may remove or shorten IDs and merge groups — then `#logo-eye` or `.spin` no longer matches anything. Keep IDs, classes, and structure for animated or scripted SVGs (SVGO has options to preserve them).
2. **You need the file to stay editable.** Strip the metadata from the copy you *ship*, not your source file — otherwise your editor loses its layers and guides.

## The command

```bash
npx svgo logo.svg -o logo.min.svg --precision 3
```

`--precision 3` sets the numeric rounding; add ID/class-preservation options when the SVG is scripted or animated.

## Key takeaways

- Editor metadata (Inkscape `sodipodi:`/`inkscape:`, Illustrator `<metadata>`), comments, XML declaration, DOCTYPE, empty groups, and default attribute values are pure dead weight — safe to strip.
- The big win is path-data rewriting (relative commands, `h`/`v` shorthand, precision rounding); 3 decimal places is the usual invisible-on-screen sweet spot.
- Two hold-back cases: SVGs whose internal IDs/classes are targeted by CSS/JS, and source files that must remain editable in a vector editor — optimize a shipping copy instead.

## References

- [What an SVG optimizer actually removes (and when to tell it not to) (GoToolsOnline, source article)](https://dev.to/gotoolsonline/what-an-svg-optimizer-actually-removes-and-when-to-tell-it-not-to-3ip1)
- [SVGO — SVG optimizer](https://github.com/svg/svgo)
