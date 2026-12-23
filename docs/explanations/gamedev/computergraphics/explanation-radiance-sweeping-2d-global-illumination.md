---
title: 'Radiance Sweeping: Directional Dynamic Programming for 2D Global Illumination'
diataxis: Explanation
domain: gamedev
topic: computer-graphics
source: HackerNews
source_url: https://jason.today/radiance-sweeping-post
date: 2026-12-22
keywords:
- knowledge-base
- computer-graphics
- gamedev
- explanations
---
# Radiance Sweeping: Directional Dynamic Programming for 2D Global Illumination

Radiance Sweeping is a scene-independent and frame-independent approach to 2D global illumination. It propagates light one pixel at a time, but reuses the previous pixel's result instead of restarting a long ray march for every pixel. The implementation in the source article uses WebGPU compute shaders written in WGSL.

![Radiance Sweeping data flow](radiance-sweeping-pipeline.svg)

## Core recurrence

Each pixel has an emitted color and a transmission factor derived from its paint alpha:

```wgsl
let paint = paintAt(pixel);
let emission = paint.rgb * paint.a;
let transmission = 1.0 - paint.a;
let outgoing = emission + transmission * light;
```

`light` is the incoming radiance from the previous column. Transparent pixels pass it through; opaque pixels replace it with their own color. Processing columns from an edge toward the interior lets each column reuse the preceding column's outgoing values.

A compute pass can process rows in parallel while iterating over columns. With 256 rows and 64 threads per workgroup, the simple implementation dispatches four workgroups per column and swaps previous/current textures between columns.

## Directions, bins, and interpolation

A single direction loses information when two light paths are averaged. Radiance Sweeping keeps directions separate and groups them into angular bins:

- Eight bins cover the full circle when reflected and axis-swapped variants are included.
- Each bin contains multiple directions, for example 16 directions per bin or 64 directions in the simpler eight-by-eight example.
- A direction's slope determines how far to sample in the previous column.
- When the sample falls between pixels, linear interpolation combines the two neighboring rows.

```javascript
const directionsPerBin = 8;
const binAngle = Math.PI / 4;
const sliceAngle = binAngle / directionsPerBin;
const slopes = [];
for (let i = 0; i < directionsPerBin; i++) {
  slopes.push(Math.tan((i + 0.5) * sliceAngle));
}
```

The article uses `mix(straight, diagonal, slope)` for this sampling. Repeated interpolation can blur a point light, so filtering and edge refinement are separate concerns.

The simple implementation uses one dispatch per column. A single-dispatch loop over columns would require synchronization with work in other workgroups, which workgroup barriers cannot provide; the author describes shared-memory tiling as a later optimization. The W3C WebGPU specification was a Candidate Recommendation Draft dated 2026-11-16 at review time, so validate the implementation against the target browser rather than treating the spec date as a stability guarantee.

## Complexity and reported performance

For an N × N drawing with K directions per bin, the source reports:

- Sweep time: **O(N²K)**.
- Sweep working memory: **O(NK)**.
- Peak memory including per-pixel drawing and lighting: **O(N² + NK)**.

The author reports under 6 ms on a 3080 Ti at 3840 × 2160, under 3 ms when computing color at one-third resolution, and under 20 ms on a phone with those settings. These are the author's measurements, not independent benchmarks. The later column-loop implementation performs 256 sequential dispatches for a 256 × 256 drawing and writes texture data that is immediately read by the neighboring pixel; shared-memory tiling is a later optimization.

## Why this matters

The algorithm replaces hundreds of naive ray steps with a directional dynamic-programming sweep while allowing geometry, materials, and lights to change every frame. Its main costs are angular resolution, interpolation blur, sequential column dependencies, and GPU synchronization. It is a useful model for reasoning about directional light propagation in other grid-based rendering algorithms.

## References

- [Original article and interactive demo: Radiance Sweeping](https://jason.today/radiance-sweeping-post)
- [Related work: Holographic Radiance Cascades](https://arxiv.org/abs/2505.02041)
- [W3C: WebGPU](https://www.w3.org/TR/webgpu/) — specification status and API reference.
