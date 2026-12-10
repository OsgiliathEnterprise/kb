---
title: 'Working Example: Animated, Meshopt-Compressed GLB in PlayCanvas'
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/motionclerk/loading-an-animated-meshopt-compressed-glb-in-playcanvas-7c9
date: 2026-12-10
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Working Example: Animated, Meshopt-Compressed GLB in PlayCanvas

A complete, minimal recipe for loading a rigged, animated, **EXT_meshopt_compression**-compressed GLB (3.9 MB instead of 50 MB) into the PlayCanvas engine from a CDN, with clip cross-fading. Live editable demo: [https://jsfiddle.net/opu2gd9n/](https://jsfiddle.net/opu2gd9n/). The key non-obvious insight: **PlayCanvas does not decode meshopt natively — you must pass a `bufferView.processAsync` callback to the container asset.** *(Update 2026-12: Engine 2.24 added native decoding — see "Engine 2.24+" below; the `processAsync` recipe remains the way for older engines and custom decoders.)*

## 1. App boot

```js
import * as pc from 'https://cdn.jsdelivr.net/npm/playcanvas@2/build/playcanvas.mjs';
import { MeshoptDecoder } from 'https://cdn.jsdelivr.net/npm/meshoptimizer@0.22.0/meshopt_decoder.module.js';

const canvas = document.getElementById('c');
const app = new pc.Application(canvas, { mouse: new pc.Mouse(canvas) });
app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
app.setCanvasResolution(pc.RESOLUTION_AUTO);
app.scene.ambientLight = new pc.Color(0.45, 0.45, 0.5);
app.start();

const camera = new pc.Entity('camera');
camera.addComponent('camera', { clearColor: new pc.Color(0.13, 0.14, 0.16), fov: 40 });
app.root.addChild(camera);

const light = new pc.Entity('light');
light.addComponent('light', { type: 'directional', intensity: 1.4 });
light.setEulerAngles(45, 30, 0);
app.root.addChild(light);
```

## 2. Decode EXT_meshopt_compression via processAsync

```js
const processBufferView = (gltfBuffer, buffers, continuation) => {
  const ext = gltfBuffer.extensions && gltfBuffer.extensions.EXT_meshopt_compression;
  if (!ext) { continuation(null, null); return; } // not compressed: engine handles it

  Promise.all([MeshoptDecoder.ready, buffers[ext.buffer]]).then(([, buffer]) => {
    const source = new Uint8Array(buffer.buffer, buffer.byteOffset + (ext.byteOffset || 0), ext.byteLength || 0);
    const result = new Uint8Array(ext.count * ext.byteStride);
    MeshoptDecoder.decodeGltfBuffer(result, ext.count, ext.byteStride, source, ext.mode, ext.filter);
    continuation(null, result);
  }).catch(err => continuation(err, null));
};

const asset = new pc.Asset('character', 'container', { url: GLB_URL }, null, {
  bufferView: { processAsync: processBufferView }
});
```

For uncompressed GLBs, drop the callback and the options object entirely.

## 3. Instantiate and cross-fade clips

```js
asset.ready(() => {
  const res = asset.resource;
  const entity = res.instantiateRenderEntity();
  app.root.addChild(entity);

  entity.addComponent('anim', { activate: true });
  const clips = res.animations.map(a => a.resource);
  clips.forEach(track => entity.anim.assignAnimation(track.name, track));

  const walk = clips.find(t => /walk/i.test(t.name)) || clips[0];
  entity.anim.baseLayer.transition(walk.name, 0);
  // on button click: entity.anim.baseLayer.transition('Running', 0.2);  // 0.2 s cross-fade
});

app.assets.add(asset);
app.assets.load(asset);
```

## 4. Gotcha: frame the camera only after the pose is evaluated

Framing on asset load cuts the character off — a **skinned mesh's AABB is only meaningful after the animated pose has been evaluated**. Defer framing:

```js
const frame = () => {
  const aabb = new pc.BoundingBox();
  let first = true;
  entity.findComponents('render').forEach(r => r.meshInstances.forEach(mi => {
    if (first) { aabb.copy(mi.aabb); first = false; } else aabb.add(mi.aabb);
  }));
  const h = Math.max(aabb.halfExtents.y * 2, 0.5);
  camera.setPosition(aabb.center.x, aabb.center.y + h * 0.1, aabb.center.z + h * 2.6);
  camera.lookAt(aabb.center);
};
setTimeout(frame, 400);
```

## Cross-engine notes (same GLB)

- **three.js** loads the same meshopt GLB (live demo: [https://jsfiddle.net/4eb7fyuz/](https://jsfiddle.net/4eb7fyuz/)) — three.js does handle meshopt via its own loader extension.
- **Godot 4** does **not** read the meshopt or quantization extensions; export a copy without them for Godot — skeleton, skin and clips then import intact.

Rule of thumb: `EXT_meshopt_compression` is a web-delivery optimization; every consumer of the asset either needs a decoder wired up (PlayCanvas: `processAsync`; three.js: `GLTFLoader` + `MeshoptDecoder`) or a plain export.

## Engine 2.24+: native meshopt decoding (verified 2026-12-10)

PlayCanvas Engine merged `feat: Decode EXT_meshopt_compression and KHR_meshopt_compression glTF buffers` — since **2.24** the engine loads Meshopt-compressed glTF natively via `meshoptInitialize`; the `processAsync` wiring above is no longer required on current engine builds. Mechanics to know when migrating:

- The glTF parser decodes compressed buffer views where it builds them, **after** any `bufferView.processAsync` hook — so an app that already passes its own decoder keeps working (its hook runs first).
- The Khronos-ratified **KHR_meshopt_compression** is supported alongside the vendor `EXT_` form; prefer KHR for new content (see gltfpack `-cz` below).
- Keep the manual recipe above for pinned older engine versions (this example imports `playcanvas@2` ESM from a CDN) and for custom pre-decode logic (e.g. transcode-before-upload).

## Production pipeline: gltfpack flags (from the meshoptimizer docs)

Authoring the 3.9 MB GLB correctly matters as much as loading it. `gltfpack` (native binary preferred over the npm package — larger files, texture compression) is the standard tool:

```bash
gltfpack -i scene.glb -o out.glb -cc -tc   # -cc = meshopt-compressed buffers, -tc = KTX2/BasisU textures
gltfpack -i scene.glb -o out.glb -cz       # highest compression: KHR_meshopt_compression (needs KHR-capable loaders)
```

- `-c` → `EXT_meshopt_compression`; `-cc` applies additional compression — serve with gzip/deflate, the codecs are designed to compress further.
- `-cz` → `KHR_meshopt_compression` (higher level); `-tc` → KTX2+BasisU textures (needs `KHR_texture_basisu`); `-si R` → simplify to ratio R.
- Quantized-but-uncompressed output uses `KHR_mesh_quantization` — three.js r111+, Babylon.js 4.1+ load it; compressed output needs three.js r122+ with `GLTFLoader.setMeshoptDecoder(MeshoptDecoder)`, Babylon.js 5.0+ decodes without setup.
- No-WebAssembly fallback: encode with `-cf` (adds uncompressed fallback buffers for legacy browsers).
- Watch out: Godot 4 reads neither meshopt nor quantization extensions — keep a plain export for it; `-kn`/`-km`/`-ke` preserve named nodes, materials and extras if your app addresses them at runtime.

## References

- **PlayCanvas Engine PR** "feat: Decode EXT_meshopt_compression and KHR_meshopt_compression glTF buffers" (2.24, `meshoptInitialize`): [https://github.com/playcanvas/engine](https://github.com/playcanvas/engine)
- **gltfpack docs** (`-cc`, `-cz`, `-tc`, decoder wiring per engine): [https://meshoptimizer.org/gltf/](https://meshoptimizer.org/gltf/)

- **DEV.to — Loading an animated, meshopt-compressed GLB in PlayCanvas** (motionclerk, 2026-12-09): [https://dev.to/motionclerk/loading-an-animated-meshopt-compressed-glb-in-playcanvas-7c9](https://dev.to/motionclerk/loading-an-animated-meshopt-compressed-glb-in-playcanvas-7c9)
- **meshoptimizer (MeshoptDecoder)**: [https://github.com/zeux/meshoptimizer](https://github.com/zeux/meshoptimizer)
- **EXT_meshopt_compression glTF extension**: [https://github.com/zeux/meshoptimizer/tree/master/gltf](https://github.com/zeux/meshoptimizer/tree/master/gltf)
- Related in this KB: `howto-cad-to-gltf-manufacturer-asset-pipeline.md`, `explanation-wasm-3ds-emulator-browser-webgl-bottlenecks.md`
