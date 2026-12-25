---
title: What a browser-based screen test can and cannot measure
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/usamafarooq/how-a-screen-test-works-under-the-hood-1bp2
date: '2026-12-25'
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# What a browser-based screen test can and cannot measure

A web page can produce useful display diagnostics, but it must distinguish **browser-reported values**, **timing estimates**, and **human observations**. It cannot act as a colorimeter or light sensor.

## Resolution and scaling

The browser reports CSS pixels and `devicePixelRatio`. Multiplying them gives physical pixels:

```text
4K panel at 150% OS scaling
2560 × 1440 CSS workspace × 1.5 = 3840 × 2160 physical pixels
```

Browser zoom is a separate variable; reset it to 100% before trusting a readout. Entering the diagonal size lets the page calculate PPI, but that is still derived from reported values rather than a direct panel measurement.

## Refresh-rate estimation

A page can request animation-frame callbacks, record timestamps, and convert the typical gap into hertz. A median gap is more robust than an average when the tab occasionally hiccups. A steady 6.94 ms gap is roughly 144 Hz; snapping 59.94 Hz to 60 Hz is also reasonable when reporting a panel's nominal rate.

This is an estimate, not a lab measurement. Variable refresh rate, battery-saver caps, and a busy tab can distort it. Report jitter and dropped frames alongside the estimate.

## Patterns that require human observation

Full-screen solid colours, primaries, yellow/cyan/magenta, grey, gradients, near-black steps, and a one-pixel checkerboard help reveal dead pixels, stuck subpixels, backlight bleed, banding, uniformity problems, and scaling artifacts. The user must inspect and record those observations; the browser cannot see the panel.

```excalidraw
{
  "type": "drawing",
  "version": 2,
  "source": "https://github.com/excalidraw/excalidraw",
  "elements": [
    {"id": "browser", "type": "rectangle", "x": 50, "y": 80, "width": 280, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#c4e0f2", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Browser APIs\ndevicePixelRatio + rAF", "fontSize": 14, "fontFamily": 1}},
    {"id": "measured", "type": "rectangle", "x": 410, "y": 80, "width": 280, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#f9e0a3", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Measured estimates\nresolution + refresh rate", "fontSize": 14, "fontFamily": 1}},
    {"id": "patterns", "type": "rectangle", "x": 50, "y": 270, "width": 280, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#d9ccff", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Full-screen patterns\ncolour + grey fields", "fontSize": 14, "fontFamily": 1}},
    {"id": "human", "type": "rectangle", "x": 410, "y": 270, "width": 280, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#cdeac0", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Human observation\ndead pixels, bleed, banding", "fontSize": 14, "fontFamily": 1}},
    {"id": "a1", "type": "arrow", "x": 330, "y": 125, "width": 80, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [80, 0]]},
    {"id": "a2", "type": "arrow", "x": 330, "y": 315, "width": 80, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [80, 0]]}
  ]
}
```

## Safe test procedure

1. Move the browser onto the display being tested, reset zoom to 100%, and clean the panel.
2. Read the resolution and enter the diagonal size for a PPI estimate.
3. Measure refresh rate with the tab visible and record jitter.
4. Run every full-screen pattern in a dim room and mark visible defects.
5. Compare the results with the advertised specifications and the retailer's return window.

Brightness, contrast ratio, and actual colour accuracy require dedicated hardware. A browser can report a claimed gamut or HDR capability, but it cannot verify the panel's real performance.

## References

- [DEV.to: How a Screen Test Works Under the Hood](https://dev.to/usamafarooq/how-a-screen-test-works-under-the-hood-1bp2)
- [Screen Test tool referenced by the article](https://www.toolsofweb.com/tools/dev/screen-test)
- [MDN: `devicePixelRatio`](https://developer.mozilla.org/en-US/docs/Web/API/Window/devicePixelRatio)
- [MDN: `requestAnimationFrame`](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)
