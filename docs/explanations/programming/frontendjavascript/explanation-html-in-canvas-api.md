---
title: 'HTML-in-Canvas API: Drawing Live DOM into 2D, WebGL, and WebGPU Canvases'
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: Chrome for Developers
source_url: https://developer.chrome.com/blog/html-in-canvas-origin-trial
date: 2026-12-25
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# HTML-in-Canvas API: Drawing Live DOM into 2D, WebGL, and WebGPU Canvases

The **HTML-in-Canvas API** (WICG proposal) lets you draw live DOM elements directly into a 2D `<canvas>`, a WebGL texture, or a WebGPU texture — while the element **remains real HTML**: still interactable, accessible, and connected to browser features (translate, find-in-page, reader mode, extensions, dark mode, DevTools). It remains experimental during an origin trial **extended through Chrome 160**. Chrome 155+ uses `content="drawable"` and optional `drawable` descendants; earlier Chrome versions used `layoutsubtree` and different method signatures. The examples below distinguish current behavior from legacy behavior where needed.

## DOM vs Canvas — and why the split is artificial

- **DOM**: rich text layout out of the box, semantic content, seamless user operations (highlight-to-copy, right-click save), and deep browser integration (a11y tools, translate, find-in-page, extensions, browser zoom, autofill).
- **Canvas/WebGL/WebGPU**: low-level pixel-grid access for high-performance 2D/3D graphics (games, Figma/Docs-style apps). But everything DOM-integrated breaks when UI is trapped inside a pixel grid — responsive text used to require custom UI logic and large bundles.

The API bridges the two: HTML lives *inside* the `<canvas>` element, and its transform is synchronized so the browser knows exactly where the element sits on screen.

## What you get by placing HTML in the canvas

- **Text layout/formatting** — multiline and bidirectional text with CSS styles applied
- **Form controls** — expressive, customizable, native behavior
- **Text selection, copy/paste, right-click** — even inside 3D scenes
- **Accessibility** — canvas content is exposed to the accessibility tree; screen readers parse it like normal HTML
- **Find-in-page** — Ctrl/Cmd+F highlights text directly inside WebGL textures
- **Indexability** — crawlers and AI agents can read text rendered into 2D/3D scenes
- **Extension integration** — a text-replacement extension updates text rendered on 3D meshes
- **DevTools** — inspect canvas content (including WebGL/WebGPU UI elements); tweak CSS in the inspector and watch the texture update

## High-level use cases

- **Large canvas-based applications**: render application UI components natively into canvas-driven workspaces (better accessibility, reduced bundle weight)
- **3D scenes and games**: fully interactable web UI in 3D — a 3D book with real DOM text, an in-game terminal with native copy/paste

## How the API works — three phases

### Phase 1: canvas setup

1. For Chrome 155+, add `content="drawable"` to `<canvas>` and mark independently drawn descendants with `drawable`. This opts the subtree into canvas layout/drawing and exposes the content to accessibility trees. Older Chrome versions use the boolean `layoutsubtree` attribute instead:

```html
<canvas id="canvas" style="width: 200px; height: 200px;" content="drawable">
  <div id="form_element" drawable>
    <label for="name">Name:</label>
    <input id="name" type="text">
  </div>
</canvas>
```

For legacy Chrome, use `<canvas layoutsubtree>` and omit the descendant `drawable` attribute. A nested `drawable` descendant is drawn independently and is excluded from its parent's drawable subtree.

2. **Size the canvas grid to the device scale factor** to avoid blurriness (use `devicePixelContentBoxSize` when available):

```js
const observer = new ResizeObserver(([entry]) => {
  const dpc = entry.devicePixelContentBoxSize;
  canvas.width  = dpc ? dpc[0].inlineSize : Math.round(entry.contentRect.width * window.devicePixelRatio);
  canvas.height = dpc ? dpc[0].blockSize  : Math.round(entry.contentRect.height * window.devicePixelRatio);
});
const supportsDevicePixelContentBox =
  typeof ResizeObserverEntry !== 'undefined' &&
  'devicePixelContentBoxSize' in ResizeObserverEntry.prototype;
const options = supportsDevicePixelContentBox ? { box: 'device-pixel-content-box' } : {};
observer.observe(canvas, options);
```

### Phase 2: rendering (inside the `paint` event)

The `paint` event fires whenever the element redraws (text highlight, user input). Render inside it:

- **2D context**: `ctx.drawElementImage(element, x, y)` draws the latest element snapshot. In Chrome 155+, it returns `void` and the browser automatically synchronizes DOM geometry, hit testing, and accessibility bounds. Older Chrome returns a `DOMMatrix` that must be applied manually.
- **WebGL**: Chrome 155+ uses `gl.texElementSubImage2D(...)` after explicitly allocating texture storage. Chrome 150–154 uses the three-argument `texElementImage2D`; older versions use the six-argument form.
- **WebGPU**: Chrome 155+ uses `queue.drawElementImageToTexture({ source: element }, { texture, size })`. Earlier versions use `copyElementImageToTexture` with different argument shapes.

```js
canvas.addEventListener('paint', () => {
  ctx.reset();
  ctx.drawElementImage(form_element, 0, 0);
  // Chrome 155+: no manual style.transform update is needed for 2D.
});
```

For Chrome &lt;155, capture the returned `DOMMatrix` and assign it to `element.style.transform`; do not mix that legacy pattern with the automatic Chrome 155+ synchronization.

### Phase 3: geometry synchronization

The browser must know where the element *physically* sits so it can map event zones (click/hover) and accessibility bounds correctly:

- **2D, Chrome 155+**: synchronization is automatic after `drawElementImage`. For manual control, pass `{ preserveElementGeometry: true }` and use `canvas.updateElementGeometry()`.
- **WebGL/WebGPU**: explicitly call `canvas.updateElementGeometry(element, { canvasTransform })` after drawing into the texture and rendering the 3D scene. The `canvasTransform` is a `DOMMatrix` describing the element's border box in canvas coordinates.

```js
canvas.addEventListener('paint', () => {
  device.queue.drawElementImageToTexture(
    { source: form_element },
    { texture: targetTexture, size: { width: 200, height: 200 } }
  );
  drawScene();

  const canvasTransform = new DOMMatrix().translate(40, 60);
  canvas.updateElementGeometry(form_element, { canvasTransform });
});
```

Legacy Chrome used `getElementTransform()` plus manual `style.transform` assignment. Current 3D code should use `updateElementGeometry()` instead.

## Library and framework support

- **Three.js**: experimental support via `THREE.HTMLTexture` — `material.map = new THREE.HTMLTexture(uiElement)`
- **PlayCanvas**: HTML texture API — `htmlTexture.setSource(htmlElement)` on the `paint` event, `material.diffuseMap = htmlTexture`
- **Babylon.js**: `BABYLON.HtmlTexture` with `material.diffuseTexture`
- **PixiJS**: support shipped in v8.19.0 via `HTMLSource` and `Sprite.from(...)`
- **CanvasUI**: an open-source UI-component library using HTML-in-Canvas

These are third-party community implementations, not official Google or Chrome-team projects; check each project's current support status before relying on it.

## Limitations (conscient, by design)

- **Cross-origin content**: the API does not work with cross-origin iframe content (security/privacy)
- **Main-thread drawing**: HTML-in-canvas is drawn with JavaScript, so scrolling and animations cannot update independently of JS the way they do outside canvas — consider scrolling the whole canvas vs. putting scrolling content inside it

## Status and ecosystem (rechecked 2026-12-25)

- The origin trial (ID 3478467762190286849) has been **extended through Chrome 160**; renew the origin-trial token to keep offering the feature.
- Chrome 150 changed WebGL/WebGPU call signatures. Chrome 155 renamed the drawing methods, replaced `layoutsubtree` with `content="drawable"`, added independently drawable descendants, required explicit WebGL texture allocation, made 2D geometry synchronization automatic, and added explicit 3D `updateElementGeometry()` synchronization. Treat implementation details as unstable during the trial.
- The living WICG explainer also describes `requestPaint()`, `captureElementImage()`/`ElementImage` snapshots that can be transferred to workers and drawn to `OffscreenCanvas`, and `updateElementGeometry()`/`clearElementGeometry()`. Community demos include a WebGL 3D book, a WebGPU jelly slider, an animated SVG billboard, and refractive selectable typography.

![Diagram 1 — explanation-html-in-canvas-api](explanation-html-in-canvas-api-excalidraw-1.svg)

## References

- [Introducing the HTML-in-Canvas API origin trial (Chrome for Developers)](https://developer.chrome.com/blog/html-in-canvas-origin-trial)
- [HTML-in-Canvas overview and current implementation docs](https://developer.chrome.com/docs/web-platform/html-in-canvas)
- [HTML-in-Canvas updates: Iterating toward a better Web API (Chrome 150/155 changes)](https://developer.chrome.com/blog/html-in-canvas-ot-changes)
- [WICG HTML-in-Canvas explainer (GitHub)](https://github.com/WICG/html-in-canvas)
- [HTML-in-Canvas Chrome Platform Status](https://chromestatus.com/feature/5172548013916160)
- [Three.js HTMLTexture documentation](https://threejs.org/docs/#HTMLTexture)
- [PlayCanvas HTML-in-Canvas developer documentation](https://developer.playcanvas.com/user-manual/graphics/advanced-rendering/html-in-canvas/)
- [Chrome.dev HTML-in-Canvas demos](https://chrome.dev/html-in-canvas/)
- [Awesome HTML-in-Canvas community demos](https://github.com/GoogleChromeLabs/css-web-ui-demos/blob/main/html-in-canvas/awesome-html-in-canvas.md)
