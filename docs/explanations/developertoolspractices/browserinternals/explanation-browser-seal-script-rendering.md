---
title: How a Browser Draws Chinese Seal Script from Stored Stroke Geometry
diataxis: Explanation
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News / YinSeal
source_url: https://dev.to/jay_yinseal/how-i-built-an-artist-chop-generator-that-draws-seal-script-in-the-browser-27mb
date: 2026-12-28
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- explanations
---
# How a Browser Draws Chinese Seal Script from Stored Stroke Geometry

The described YinSeal pipeline is `name → characters → seal-script glyph data → layout → SVG → raster preview`. It uses no image model. Procedural vector geometry provides crisp output at any size, consistent stroke weight, and deterministic results for the same inputs.

## Store geometry, not finished SVGs

Each glyph entry stores strokes in a normalized coordinate space of roughly **1000×1000**, plus precomputed bounds:

```javascript
const glyph = {
  char: "印",
  strokes: [
    { type: "poly", points: [[120, 200], [880, 200], [880, 320]], width: 1.0 },
    { type: "cubic", from: [300, 420], c1: [300, 300], c2: [700, 300], to: [700, 420], width: 0.9 }
  ],
  bounds: { x: 80, y: 80, w: 840, h: 840 }
};
```

Storing polylines and cubic paths instead of complete SVG strings allows restyling, mirroring, scaling, and red/white mode changes without regenerating every glyph.

## Lay out square and round seals

The layout engine assigns characters to cells. Four-character square seals use two columns with right-to-left reading order; two-character seals stack vertically. Round seals place scaled glyphs inside an inscribed circle. Uniform scaling preserves geometry, while stroke width remains relative to the cell so dense characters do not become hairlines.

```text
for each character:
  scale = min(cell.w / glyph.bounds.w, cell.h / glyph.bounds.h)
  place glyph at cell.center with scale
```

## Render red and white modes with the same geometry

Red mode draws colored strokes and a border. White mode is a boolean subtraction, not merely a color swap: a filled red field is masked by the character strokes so they become holes. SVG masks or compound paths preserve identical stroke geometry across modes.

The serializer emits SVG paths with stroke width, color, and round line caps. The SVG is the source of truth for preview and high-resolution rasterization. Keeping clean rasterization on the server also lets the service regenerate the same output from validated design parameters.

## References

- [How I built an artist chop generator that draws seal script in the browser](https://dev.to/jay_yinseal/how-i-built-an-artist-chop-generator-that-draws-seal-script-in-the-browser-27mb)
- [YinSeal artist chop demonstration](https://yinseal.org/chinese-artist-chop)
