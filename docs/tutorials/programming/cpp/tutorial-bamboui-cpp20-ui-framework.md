---
title: 'BamboUI: Build a First C++20 Window and Evaluate the Renderer Claims'
diataxis: Tutorial
domain: programming
topic: cpp
source: HackerNews
source_url: https://bamboui.art/
date: 2026-12-29
keywords:
- knowledge-base
- cpp
- programming
- tutorials
---
# BamboUI: Build a First C++20 Window and Evaluate the Renderer Claims

BamboUI is a C++20 desktop UI library for Linux and Windows. The website presents value-semantic handles, chained calls, a retained component tree, `Signal<T>` reactivity, hot reload, and a Dawn/WebGPU renderer. The getting-started path is small enough to try directly, but the repository version and platform must be pinned before treating the example as buildable.

![BamboUI component tree and Dawn rendering pipeline](bamboui-component-render-pipeline.svg)

## From zero to a window

The published commands are:

```bash
./build.sh --linux
./build/bamboo_text_example
```

The first-window source includes `<bamboo/bamboo.hpp>` and constructs an `Element` tree from a plain function:

```cpp
#include <bamboo/bamboo.hpp>
using namespace bamboo;

Element view(Ui& ui) {
  Element root = ui.components().create(
    "base", ui, Props{}
      .set("padding", 32.0)
      .set("gap", 12.0));
  root.child(ui.components().create(
    "text", ui, Props{}
      .set("value", "Hello, BamboUI")
      .set("size", 28.0)));
  return root;
}

int main() {
  return App::run(
    WindowOptions{.title = "Hola"},
    Theme::dark(), view);
}
```

This is a source-based example, not a command executed during this KB run. Confirm the current header, `App::run` signature, and build script against the pinned revision before using it in a project.

## Architecture to inspect

- **Components as folders:** each component contains a manifest plus props, logic, and UI files; CMake discovers component folders rather than requiring edits to core files.
- **Renderer:** the public Dawn wrapper targets Vulkan, D3D12, and Metal, with WGSL diagnostics, content-hashed pipeline caches, offscreen targets, and instanced shapes.
- **UI model:** animations and timelines, springs, Canvas2D/Scene3D batching, text shaping, images, and post effects are part of the library rather than a separate markup runtime.
- **Application integration:** hot reload, DevTools, and embedding when an application needs its own loop.

## Benchmark claims are environment-specific

The site reports a same-machine X11 comparison on an Intel Core i3-3240, Intel HD Graphics 2500, and Linux 6.8. Representative published values include **39.6 MiB animated RSS**, **35 ms time to first render**, and **26.8 MiB animated PSS** for a 25-card/32-bar dashboard. It also claims 3.2–4.2× less animated RSS than GPUI, egui, and iced and 3.8× less PSS in one comparison.

These figures were not independently validated here. RSS and PSS are different measurements, and absolute results depend on the scene, driver, window manager, and machine. Reproduce the published methodology before choosing a framework based on them.

## Validation checklist

1. Pin the BamboUI revision and build dependencies.
2. Build the first-window example on the target OS and GPU backend.
3. Test component discovery, reactivity, hot reload, and embedding in the intended application loop.
4. Reproduce benchmarks with identical scenes and report RSS, PSS, first-render time, and methodology separately.

## References

- [BamboUI project and getting-started guide](https://bamboui.art/)
- [Published GPUI comparison](https://bamboui.art/docs/benchmarks/vs/gpui/gpui)
- [Published egui comparison](https://bamboui.art/docs/benchmarks/vs/egui/egui)
- [Published iced comparison](https://bamboui.art/docs/benchmarks/vs/iced/iced)
