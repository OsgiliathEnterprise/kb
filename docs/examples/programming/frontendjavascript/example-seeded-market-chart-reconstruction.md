---
title: Seeded RNG and Layered Data for a Long-Range Market Chart
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/deeptimemarkets/how-do-you-chart-a-stock-market-for-ancient-babylon-building-a-5000-year-market-chart-2k9n
date: 2026-12-28
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Seeded RNG and Layered Data for a Long-Range Market Chart

The source article describes a plain JavaScript canvas chart covering 3000 BC to today. Its most important technical distinction is between measured prices and a reconstruction: the early historical line is an informed model, not a continuous stock-market record.

## Three data layers

| Period | Data represented |
| --- | --- |
| 1928 to today | Real daily prices; highs/lows are available from 1962, earlier periods primarily closes |
| 1871–1927 | Real monthly prices from Robert Shiller's long-run US index, interpolated for daily display |
| 3000 BC–1870 | Reconstruction from dated anchors and seeded random movement; not measured prices |

Source check (2026-12-28): the method article describes about **250 historical anchor points**. Crises are tied to dated events, and each reconstructed crash starts on the event's best-known date rather than before its cause. The surrounding random path is an informed visualization model, not a continuous measured price series; the project cites patchy evidence such as Babylonian market records, the Roman denarius's silver content, and Diocletian's price edict.

## Deterministic random movement

The article uses a small seeded generator and a clipped Box–Muller normal:

```javascript
function rng(s) {
  return () => {
    s = s + 0x6D2B79F5 | 0;
    let t = Math.imul(s ^ s >>> 15, 1 | s);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function gauss(r) {
  let u = 0;
  while (!u) u = r();
  const g = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r());
  return Math.max(-2.5, Math.min(2.5, g));
}
```

The closure retains the seed state, `Math.imul` provides 32-bit integer multiplication, and `gauss` avoids `log(0)` and clips extreme values to `[-2.5, 2.5]`. A fixed seed makes the rendered path repeatable across loads.

## Rendering and state

The article draws directly on `<canvas>` without a charting library, renders at `devicePixelRatio` for sharp candles, builds one daily base series before aggregating weekly/monthly/quarterly/yearly/10-year candles, and stores view settings in the URL hash so a shared link reproduces the view.

[Excalidraw diagram: measured versus reconstructed data layers](example-seeded-market-chart-reconstruction.svg)

## Interactive behavior and verification limits

The source-documented interactive chart also supports logarithmic/normal scales, move measurement, trend lines, horizontal lines, rectangles, Fibonacci levels, event navigation, share links, and PNG snapshots. The full canvas application was not run in this maintenance pass.

The RNG/gauss primitives were checked with Node.js 22.22.3 on 2026-12-28: identical seeds produced identical sequences, and 10,000 generated normal samples remained within the intended `[-2.5, 2.5]` clip range.

## References

- [How do you chart a stock market for ancient Babylon? (DEV.to, original article)](https://dev.to/deeptimemarkets/how-do-you-chart-a-stock-market-for-ancient-babylon-building-a-5000-year-market-chart-2k9n)
- [Deep Time Markets original post](https://deeptimemarkets.blogspot.com/2026/12/how-we-built-5000-year-market-chart.html)
- [Interactive chart](https://deeptimemarkets.blogspot.com/p/chart.html)
