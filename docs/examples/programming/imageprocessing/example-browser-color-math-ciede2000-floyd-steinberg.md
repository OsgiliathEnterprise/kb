---
title: 'Browser Color Math That Survives Edge Cases: CIEDE2000, CMYK TAC Limits, Float32Array
  Floyd-Steinberg'
diataxis: Example
domain: programming
topic: image-processing
source: DEV.to Tech News
source_url: https://dev.to/lifevor/color-math-in-the-browser-ciede2000-cmyk-ink-limits-and-floyd-steinberg-dithering-in-typescript-2md0
date: 2026-12-07
keywords:
- knowledge-base
- image-processing
- programming
- examples
---
# Browser Color Math That Survives Edge Cases: CIEDE2000, CMYK TAC Limits, Float32Array Floyd-Steinberg

Four silent-failure traps in client-side color pipelines, and the typed, tested patterns that close them (from a production print-separation / Pantone-matching / grayscale stack in pure TypeScript + Vitest).

## Trap 1 — RGB→CMYK divides by zero on pure black

`K = 1 - max(R', G', B')`; the C/M/Y formulas divide by `(1 - K)` — which is **0 when R=G=B=0**, yielding `NaN%`. Guard the branch explicitly and separate exact math from display-rounded output:

```ts
export function rgbToExactCmyk(rgb: RgbColor): CmykColor {
  const safe = normalizeRgb(rgb);
  const rPrime = safe.r / 255, gPrime = safe.g / 255, bPrime = safe.b / 255;
  const maxChannel = Math.max(rPrime, gPrime, bPrime);
  const k = 1 - maxChannel;

  if (maxChannel === 0) return { c: 0, m: 0, y: 0, k: 100 };  // pure black guard

  return {
    c: Math.min(100, Math.max(0, ((1 - rPrime - k) / maxChannel) * 100)),
    m: Math.min(100, Math.max(0, ((1 - gPrime - k) / maxChannel) * 100)),
    y: Math.min(100, Math.max(0, ((1 - bPrime - k) / maxChannel) * 100)),
    k: Math.min(100, Math.max(0, k * 100)),
  };
}
```

Companion prepress checks on the plates:

- **Total Ink Coverage (TAC):** `C+M+Y+K` (0–400%) against limits **300 coated / 280 uncoated**; flag `over_limit` (`tac > limit`) and `caution` (`tac >= limit - 20`).
- **Additive gamut heuristic:** high-saturation (≥ 0.85) + high-brightness (≥ 0.82) colors (e.g. neon green) compress badly in CMYK offset — with an explicit exception for near-process yellow (`r >= 220 && g >= 210 && b <= 40`).
- **WCAG 2.1 swatch text:** piecewise sRGB linearization `s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4` → `relativeLuminance`, dark text when `relativeLuminance > 0.179`.
- **Input boundary as discriminated union:** `parseHexOrRgbInput` returns `'empty' | 'invalid_format' | 'out_of_range'`, and **requires `#` for 3-digit hex** (`#f0a`) so `"123"` can't be ambiguous between hex and an RGB triplet.

## Trap 2 — ΔE76 misranks blues and near-neutrals; use CIEDE2000

Euclidean CIELAB distance (`ΔE76`) drifts in saturated blues and near-neutrals. Rank spot-color swatches with **CIEDE2000** (Sharma, Wu & Dalal 2005, `kL = kC = kH = 1`), which layers three corrections on raw Lab deltas:

1. **Neutral-axis chroma rescaling (`g`)**: stretches `a*` via `1 + 0.5 * (1 - Math.sqrt(cBar7 / (cBar7 + 25 ** 7)))`.
2. **Hue wraparound** across 180°/360° with an achromatic guard on `c1Prime * c2Prime === 0`.
3. **Blue-region rotation (`rT`)** centered at `hBarPrime = 275°` (width 25°) so saturated blues stop over-penalizing small hue shifts.

```ts
const cBarPrime7 = cBarPrime ** 7;
const rC = 2 * Math.sqrt(cBarPrime7 / (cBarPrime7 + POW_25_7));
const deltaTheta = 30 * Math.exp(-(((hBarPrime - 275) / 25) ** 2));
const lTerm = (lBarPrime - 50) ** 2;

const dL = deltaLPrime / (1 + (0.015 * lTerm) / Math.sqrt(20 + lTerm));
const dC = deltaCPrime / (1 + 0.045 * cBarPrime);
const dH = deltaHPrime / (1 + 0.015 * cBarPrime * t);
const rT = -Math.sin(2 * deltaTheta * DEG_TO_RAD) * rC;

return Math.sqrt(dL * dL + dC * dC + dH * dH + rT * dC * dH);
```

**Anchor the implementation to published vectors** (Sharma et al. Table 1) so sign/wraparound regressions fail CI:

```ts
expect(ciede2000({l: 50.0, a: 2.6772, b: -79.7751}, {l: 50.0, a: 0.0, b: -82.7485})).toBeCloseTo(2.0425, 4);
expect(ciede2000({l: 50.0, a: 3.1571, b: -77.2803}, {l: 50.0, a: 0.0, b: -82.7485})).toBeCloseTo(2.8615, 4);
```

Path into Lab: subtractive RGB `255 * (1 - C/100) * (1 - K/100)` → D65 XYZ (`0.95047 / 1.00000 / 1.08883`) → CIELAB with `t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116`. Pre-index coated/uncoated Lab values once at module load. **Paper-stock simulation** (coated→uncoated): lightness lift `l + (100 - l) * 0.08`, chroma softening `a * 0.86, b * 0.86` — preserves pure white (`L=100, a=b=0, ΔE00=0`) while shifting saturated swatches (e.g. Pantone 1505 C vs 1505 U).

## Trap 3 — Floyd-Steinberg in a Uint8ClampedArray flattens halftones

Diffusing error back into a `Uint8ClampedArray` **clamps negative residuals** (`oldVal - 255 → 0`), destroying the error signal. Accumulate in a `Float32Array`, write `0 | 255` output to a fresh buffer, keep alpha untouched, and validate the buffer up front:

```ts
// validatePixelBuffer throws RangeError if data.length !== width * height * 4
const grayBuffer = new Float32Array(pixelCount);   // float accumulation — critical
// per pixel: out = gray >= 128 ? 255 : 0; err = gray - out;
// distribute: 7/16 right, 3/16 bottom-left, 5/16 bottom, 1/16 bottom-right
// output[idx] = output[idx+1] = output[idx+2] = out; output[idx+3] = source[idx+3]; // alpha preserved
```

## Trap 4 — naive gray averages weight blue like green

`(R+G+B)/3` is perceptually wrong. Use **ITU-R BT.709** `0.2126 R + 0.7152 G + 0.0722 B` (pure red → 54.2, pure green → 182.4, pure blue → 18.4). Model modes as a discriminated union: linear variants `'bt709' | 'bt601' | 'average' | 'lightness'` separated from parameterized `'threshold'` (`{ threshold: number }`) and `'floyd-steinberg'`. Contrast adjustment: `F = (259 * (C + 255)) / (255 * (259 - C))` with `C = clampAdjustment(contrast) * 2.55`, guaranteeing `F === 1` at contrast 0 and flattening all tone to 128 at `-100`.

## The invariant

Three boundaries enforced in pure TypeScript and verified in Vitest: **short-circuit zero-luminance division** in CMYK separation, **benchmark CIEDE2000 hue wraparound against Sharma Table 1 pairs**, and **diffuse Floyd-Steinberg residuals in Float32Array** without mutating input pixels or stripping alpha.

## References

- DEV.to source: [Color Math in the Browser: CIEDE2000, CMYK Ink Limits, and Floyd-Steinberg Dithering in TypeScript](https://dev.to/lifevor/color-math-in-the-browser-ciede2000-cmyk-ink-limits-and-floyd-steinberg-dithering-in-typescript-2md0)
- Sharma, Wu, Dalal (2005): [The CIEDE2000 Color-Difference Formula (implementation notes with test data)](https://www.ece.rochester.edu/~gsharma/ciede2000/ciede2000noteCRNA.pdf)
- Live implementations referenced by the article: [RGB→CMYK](https://lifevor.com/en/tools/rgb-to-cmyk-converter/), [CMYK→Pantone](https://lifevor.com/en/tools/cmyk-to-pantone-converter/), [B&W converter](https://lifevor.com/en/tools/convert-image-to-black-and-white/)
