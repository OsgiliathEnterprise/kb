---
title: Shrink WebAssembly Binaries Without Source Using wasmshake
diataxis: How-to Guide
domain: programming
topic: webassembly
source: DEV.to Tech News
source_url: https://dev.to/fntai__top/shaking-63-mib-of-webassembly-down-to-129-mib-without-source-code-538k
date: '2026-12-29'
keywords:
- knowledge-base
- webassembly
- programming
- how-to
---
# Shrink WebAssembly Binaries Without Source Using wasmshake

`wasmshake` removes dead code from an already compiled `.wasm` binary. It does not require the original source or a rebuild. The key distinction is between **static** reachability and **profile-guided** reachability: large reductions usually come from the latter, which removes code that representative inputs never execute.

![Profile-guided WebAssembly reduction](wasmshake-profile-flow.svg)

## Procedure

1. **Instrument the module and run representative workloads.**

   ```bash
   wasmshake instrument app.wasm -o app.inst.wasm
   ```

   Run `app.inst.wasm` on inputs resembling real traffic and save the trace. The guide's JavaScript example uses `extractTraceFromInstance(instance)` from `wasmshake/split` and writes the result to `trace.json`.

2. **Shake using the profile.**

   ```bash
   wasmshake shake app.wasm -o app.small.wasm \
     --profile=trace.json --on-cold=trap
   ```

   Running `shake` without `--profile` is static mode. Rust LTO, Go, NetWasm, and `wasm-opt` builds often have little unreachable code left, so a near-zero reduction is expected in that mode.

3. **Verify with held-out inputs.**

   ```bash
   wasmshake verify-shake app.wasm app.small.wasm
   ```

   The documented check treats an input as identical, trapped, or wrong. A trap indicates a coverage gap; a wrong answer fails the check. Verification covers the tested inputs, not every possible execution.

4. **Alternatively, automate the loop.**

   ```bash
   npx wasmshake auto --wasm=app.wasm \
     --run=train.mjs --check=unseen.mjs --out=dist/shaken
   ```

   Here `train.mjs` and `unseen.mjs` load `process.env.WASMSHAKE_WASM_PATH` and print results.

## Cold-code policies and risks

- `--on-cold=trap` makes an input that needs removed code fail explicitly. Keep the full binary as a fallback.
- `--on-cold=split` moves cold code into a second module loaded on first use. Prefer this for open-ended inputs such as uploaded images or arbitrary SQL.
- `--static-only` turns profile-guided flags into errors and preserves the static guarantee.
- Avoid `--gc-data-profile` where a wrong result is unacceptable; the guide says `verify-shake` rejects it.
- `wasmshake heal` can map production trap stacks back to pruned functions so the next profile retains them.

## Reported measurements

The project README reports, for unmodified npm packages in V8 with identical outputs on held-out inputs, that `@biomejs/wasm-web` fell from **63.47 MiB to 1.29 MiB** and V8 compile time improved **31×**. Other reported reductions include DuckDB-Wasm **34.25 → 2.21 MiB**, FFmpeg Core **30.64 MiB → 996.5 KiB**, and ONNX Runtime Web **14.16 MiB → 166.2 KiB**. These are workload-specific author measurements, not guaranteed results for another module.

## References

- [Original article: Shaking 63 MiB of WebAssembly down to 1.29 MiB](https://dev.to/fntai__top/shaking-63-mib-of-webassembly-down-to-129-mib-without-source-code-538k)
- [wasmshake repository and measured results](https://github.com/sudo-kw/wasmshake)
- [wasmshake usage guide](https://raw.githubusercontent.com/sudo-kw/wasmshake/main/guide.md)
- [npm package and bundler plugins](https://www.npmjs.com/package/wasmshake)
