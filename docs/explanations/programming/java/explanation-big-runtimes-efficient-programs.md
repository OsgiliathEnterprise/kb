---
title: Big Runtimes Make Efficient Programs — Why JIT and Moving GC Beat Compile-Time
  Decisions at Scale
diataxis: Explanation
domain: programming
topic: java
source: Inside Java
source_url: https://inside.java/2026-12-10/devoxxbelgium-big-runtimes-efficient-program/
date: '2026-12-11'
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Big Runtimes Make Efficient Programs — Why JIT and Moving GC Beat Compile-Time Decisions at Scale

Ron Pressler's Devoxx Belgium 2026 talk (Inside Java) attacks a widespread intuition: languages with **small runtimes** (C, C++, Rust, Go-style AOT) extract more information at compile time, so AOT-compiled programs "must" be faster. The claim of the talk: **this intuition is wrong**, especially for large programs — a large runtime like the JVM can improve both convenience *and* performance.

![Big runtime vs small runtime](explanation-big-runtimes-efficient-programs.svg)

## The talk's core argument (from the abstract)

- Every language except Assembly has a runtime; Java's is comparatively **large**.
- Small-runtime languages make more decisions at compile time — but **AOT compilation and manual (or statically-determined) memory management introduce performance overheads** that become significant *especially in large programs*.
- The JVM started as an OS/hardware abstraction layer, but quickly became clear that **JIT compilers and moving garbage collectors serve as optimization vehicles** that pay back the overheads small-runtime languages incur — making the JVM "an ideal target for large programs".
- Conclusion: the simplistic convenience/performance tradeoff is false; the real tradeoffs are "more complex and interesting".

## Why deferring decisions to runtime wins (background)

Fleshing out the mechanisms behind the claim (standard HotSpot behavior, contextualized with the talk's tags HotSpot / Project Leyden / Project Valhalla):

- **Profile-guided speculation.** AOT must compile for all possible inputs; the JIT observes actual branch frequencies, receiver types, and loop trip counts, then speculates (inlining, devirtualization, unrolling) and **deoptimizes** safely when a speculation fails. Compile-time compilers have no second chance once code is emitted.
- **Moving GC as an optimizer, not just an allocator.** Because the collector may relocate objects, the JVM is free to choose layouts and allocations the program never sees: young/old segregation, escape-scalarized objects, and — the Valhalla connection — **flattened value-type fields** inline in arrays and objects, which static layouts cannot do while keeping reference semantics.
- **Where AOT genuinely wins**: predictable startup and peak-time certainty (serverless cold starts, real-time). The honest tradeoff is *when* information is available, not *whether* the runtime is "overhead".
- **Project Leyden is the synthesis**: a *static image / AOT cache* that captures AOT-compiled code and heap snapshots produced by the *runtime's own profiling machinery* — recovering fast startup **without abandoning the JIT's later profile-guided work**. That is exactly "big runtimes make efficient programs": AOT as a cache of runtime-optimized state, not a replacement for the runtime.

## Consequences for architecture decisions

- Choosing an implementation language by "runtime size = speed" is a category error; measure at your program's scale. Overheads of manual/static memory management compound with program size (fragmentation, inability to relocate/repack, whole-program link constraints).
- For large, long-running services, the JVM's profile-guided optimization budget amortizes; for tiny short-lived CLI tools, small runtimes still win outright.
- Valhalla (value classes) and Leyden (static image) both *increase* rather than decrease the runtime's sophistication — the roadmap itself encodes the talk's thesis. See the related notes on the JDK 28 value-class preview and the Leyden/Babylon/Detroit roadmap.

*Caveat: this note combines the published talk abstract with standard HotSpot background; the full talk is in the Devoxx Belgium 2026 playlist (link below).*

*Source availability (2026-12-11): the inside.java origin intermittently returns 404 for the article path although the post is linked from the site homepage and its text is present in search indexes; the YouTube recording is live. Confirmed 2026-12-11 04:30: cached CDN 404 (GitHub Pages/Varnish x-cache HIT) while homepage still links the exact href — upstream deploy issue, not a fabricated source. Re-check the article URL later.*

## References

- Original article: [Big Runtimes Make Efficient Programs — Inside Java](https://inside.java/2026-12-10/devoxxbelgium-big-runtimes-efficient-program/)
- Talk recording (verified live 2026-12-11): [Big Runtimes Make Efficient Programs — Ron Pressler, Devoxx Belgium 2026 (YouTube)](https://www.youtube.com/watch?v=jLdIHM_EVx4)
- Talk recording context: [Devoxx Belgium 2026 playlist — Inside Java](https://www.youtube.com/playlist?list=PLDH5XPPpzxzc)
- Related in vault: `explanation-java-next-roadmap-leyden-babylon-detroit.md`, `Java-Fundamentals/explanation-jdk-28-value-classes-preview.md`, `explanation-valhalla-ticker-value-class.md`
