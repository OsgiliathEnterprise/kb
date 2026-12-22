---
title: Compiling JavaScript and TypeScript with Bun 1.5 AOT
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: TheNewStack
source_url: https://thenewstack.io/bun-javascript-aot-compiler/
date: 2026-12-22
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Compiling JavaScript and TypeScript with Bun 1.5 AOT

Bun 1.5 added stable-release access to `bun compile`, an **experimental ahead-of-time compiler** that produces a native executable. Unlike `bun run` or `bun build --compile`, the AOT path performs compilation at build time and the resulting program runs without a JIT or an installed Bun runtime.

## Build both variants

```bash
bun upgrade
bun compile ./server.ts --outfile server-aot
bun compile --no-aot ./server.ts --outfile server-jit
./server-aot
```

The equivalent programmatic form is:

```ts
await Bun.build({
  entrypoints: ["./server.ts"],
  compile: { aot: true, outfile: "./server" },
});
```

`bun compile` follows imports, includes npm dependencies, and type-checks TypeScript under the project's `tsconfig.json`. Type errors stop the build. Builds are platform-specific: use CI or a container when building on one OS/architecture and deploying to another.

## Evaluate the trade-offs

Bun reported that an Express application started 3.5× faster and used 39% less memory than under its JIT; Claude Code reported 40% lower memory and CPU. These are vendor benchmarks, not portable guarantees. The article also notes that warmed JIT servers can handle more requests per second: AOT Express and Fastify throughput was 11% and 20% lower in Bun's comparison.

The official AOT documentation recommends staying with the JIT when hot code is untyped npm JavaScript, code is generated with `new Function`, methods of built-in objects are replaced, or runtime-loaded WebAssembly is required. Use `bun compile --explain` to identify slow paths and compare both executables under the same load. Compatibility with automatic OpenTelemetry instrumentation is also a compatibility limitation called out in the article.

## References

- [The New Stack: Bun 1.5 AOT compiler](https://thenewstack.io/bun-javascript-aot-compiler/)
- [Bun 1.5 release announcement](https://bun.com/blog/bun-v1.5)
- [Bun AOT compiler documentation](https://bun.com/docs/compiler/aot)
