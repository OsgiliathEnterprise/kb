---
title: Blood and the Experimental WebAssembly Web Framework
diataxis: Explanation
domain: programming
topic: blood
source: TheNewStack
source_url: https://thenewstack.io/opencode-blood-web-framework/
date: '2026-12-29'
keywords:
- knowledge-base
- blood
- programming
- explanations
---
# Blood and the Experimental WebAssembly Web Framework

Blood is Anomaly's general-purpose, MIT-licensed programming language. It compiles to native code and WebAssembly and uses compile-time ownership checks rather than a garbage collector or explicit Rust-style lifetime parameters. The project is early pre-alpha: the repository warns that it will change without backward compatibility before 1.0, the ownership checker has known gaps, and cryptography/TLS are unaudited and must not be used in production.

The separate `blood-web` repository is an experimental framework for writing pages and interactive islands in Blood. It is not yet a production React replacement.

![Blood Web delivery tiers](blood-web-wasm-islands.svg)

## Delivery model

- **Tier 0:** static HTML with 0 B of JavaScript and 0 B of WebAssembly.
- **Tier 1:** a small framework JavaScript runtime for operations such as copy buttons, tabs, and themes, still with no WASM island.
- **Tier 2:** custom islands compiled to zero-import `wasm32` modules. The browser loads the WASM, runs `init`, builds the view, and adopts server-rendered DOM nodes instead of recreating the page.

The framework itself still ships dependency-free JavaScript: the repository README describes about 3,300 lines across six files, including a DOM patcher and optional graphics/audio/worker adapters. Thus “no JavaScript” means no user-written JavaScript, not a JavaScript-free runtime. The article's line count differs from the repository README, so treat such counts as snapshots of a fast-moving project.

The islands need no `wasm-bindgen`, Node, npm, or Vite in the build. Repository measurements in the current `dev` README (JavaScript measured December 28, 2026) report `blood-dom.min.js` at 41,106 B raw and 13,058 B Brotli, while `counter.wasm` is 125,380 B raw and 40,043 B Brotli. Earlier revisions contain different JavaScript sizes; cite the revision when quoting them. A tiny hand-written JavaScript widget can therefore be smaller than a WASM island.

## Current limitations

The README's feature list says there is no built-in production web server, development server, or hot reload, but `js/serve.mjs` provides a local preview helper with `--dev`, `EventSource`, and `location.reload()`. Treat the framework as lacking a full production web server while acknowledging this preview helper; do not claim that no reload mechanism exists anywhere in the repository. Streaming, live sessions, and routing remain early or partial. The article's React/Solid timings are author-reported benchmark results, not a reproducible comparison by themselves.

## References

- [The New Stack article: Meet Blood](https://thenewstack.io/opencode-blood-web-framework/)
- [Blood language repository and security warnings](https://github.com/anomalyco/blood)
- [Blood Web repository, delivery tiers, and measurements](https://github.com/anomalyco/blood-web)
