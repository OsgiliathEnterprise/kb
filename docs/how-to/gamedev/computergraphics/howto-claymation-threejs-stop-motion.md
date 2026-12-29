---
title: How to Build and Render Claymation Scenes with Three.js
diataxis: How-to Guide
domain: gamedev
topic: computer-graphics
source: HackerNews
source_url: https://github.com/fournarin/claymation
date: 2026-12-28
keywords:
- knowledge-base
- computer-graphics
- gamedev
- how-to
---
# How to Build and Render Claymation Scenes with Three.js

The MIT-licensed **claymation** project (package version 1.5.0 in `package.json`) provides both an agent skill and an npm package for procedural stop-motion clay scenes, loops, web pages, and small games. It uses Three.js rather than image or video generation models.

## 1. Install the skill or package

For coding agents:

```bash
npx skills add fournarin/claymation
```

For direct use in a JavaScript project:

```bash
npm install claymation three@0.162.0
```

The headless renderer requires **Node 22 or newer**; video output also needs `ffmpeg`. The README pins Three.js **0.162.0** for headless-gl's WebGL1 path, while `package.json` declares Node `>=22` and optional `gl` `10.0.0-rc.1`.

## 2. Create a scene module

Copy `skills/claymation/assets/scenes/starter.js`, or write a small ES module exporting `meta` and `build()`. A scene needs no Three.js imports because the kit, scene, camera, and aspect are supplied by the renderer. Put `{"type":"module"}` in the scene folder's `package.json` to avoid Node module warnings.

A minimal scene based on the upstream example is:

```js
export const meta = {
  seconds: 2,
  light: "golden",
  set: { backdrop: 0xf1d9c4 }
};

export function build({ kit, scene, camera, aspect }) {
  const { sd, piece, hop, squash } = kit;
  kit.frame(camera, aspect, {
    target: [0.3, 0.45, 0], width: 5.6, height: 2.6
  });

  const ball = piece(
    sd.sphere(0, 0.25, 0, 0.25),
    [-0.3, 0, -0.3, 0.3, 0.55, 0.3],
    0xe8848f
  );
  ball.position.set(2.3, 0, 0.3);
  scene.add(ball);

  return {
    update(t) {
      const h = hop(t, 1, 0.25);
      ball.position.y = h.y;
      squash(ball, h.s);
    }
  };
}
```

For a loop, `update(t)` should be a pure function of `t`; the upstream skill uses **12 poses per second** (“on twos”).

## 3. Render and inspect

From the skill folder, install its renderer dependencies once and render a still plus a contact sheet:

```bash
cd <skill folder> && npm install
node scripts/render.mjs path/to/scene.js --still 1.5 --out out/name
node scripts/render.mjs path/to/scene.js --sheet 6 --out out/name
node scripts/render.mjs path/to/scene.js --loopcheck
```

Or use the npm package CLI:

```bash
npx claymation hello.js --still 1 --size 4k
npx claymation hello.js --webp
npx claymation hello.js --mp4
npx claymation hello.js --glb
npx claymation hello.js --obj --at 0.5
```

Inspect actual frames before delivery. The upstream checklist covers melted joins, contact shadows, framing, loop closure, and web triangle budgets. `--stats` reports build time, triangle count, and expensive pieces.

## 4. Deliver in the chosen format

- Stills and loops: `--still`, `--webp`, `--mp4`, or `--gif`.
- Browser pages: import `mountStage` from `claymation/mount` and pass the scene and a canvas.
- 3D export: `--glb` includes the sculpted pieces, camera, and stop-motion keyframes; `--obj` exports a pose. Shader-drawn finger marks and the “boil” are not part of the exported geometry.

![Claymation scene rendering pipeline](claymation-render-pipeline.svg)

## References

- [claymation repository](https://github.com/fournarin/claymation)
- [Upstream agent-skill workflow](https://github.com/fournarin/claymation/blob/main/skills/claymation/SKILL.md)
- [Upstream package metadata](https://github.com/fournarin/claymation/blob/main/package.json)
