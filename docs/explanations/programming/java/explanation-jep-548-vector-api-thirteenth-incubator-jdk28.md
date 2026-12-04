---
title: 'JEP 548 — Vector API (Thirteenth Incubator) Targeted to JDK 28: Float16 Lanes
  and SVE Shapes'
diataxis: Explanation
domain: programming
topic: java
source: inside java
source_url: https://inside.java/2026/12/04/jep548-target-jdk28/
date: 2026-12-04
keywords:
- knowledge-base
- java
- programming
- explanations
---
# JEP 548 — Vector API (Thirteenth Incubator) Targeted to JDK 28: Float16 Lanes and SVE Shapes

[JEP 548](https://openjdk.org/jeps/548) re-incubates the Vector API in **JDK 28** — its thirteenth round of incubation, following JEP 338 (JDK 16), 414, 417, 426, 438, 448, 460, 469, 489, 508, 529, and [537](https://openjdk.org/jeps/537). Owner: Paul Sandoz; reviewed by Vladimir Ivanov. The API's purpose is unchanged: express SIMD vector computations in Java that **reliably compile at run time to optimal vector instructions** on supported CPUs, instead of gambling on HotSpot's auto-vectorizer.

## What actually changed in this round

One notable addition: **`Vector<Float16>` support**. Lanes hold 16-bit floating-point numbers in the [IEEE 754 binary16](https://en.wikipedia.org/wiki/Half-precision_floating-point_format) format, backed by the existing value-based class `Float16` (maps to primitive `short` storage). This matters for ML/inference workloads where half-precision is the native format of many accelerators.

## The API surface (what the JEP specifies)

- **`Vector<E>`** — abstract class; `E` is the *boxed* type of the scalar element (`Byte`, `Short`, `Integer`, `Long`, `Float`, `Double`, plus `Float16`). Boxing-as-proxy-for-primitives is forced by current Java generics and will likely change when Project Valhalla lands.
- **`VectorSpecies<E>`** — describes a vector *shape*: size in bits governs mapping to hardware registers; lane count = shape size ÷ element size. Example from the JEP: `static final VectorSpecies<Float> SPECIES = FloatVector.SPECIES_PREFERRED;`
- **Shapes**: 64, 128, 256, 512 bits, plus **max** — the maximum vector size of the current CPU. The max shape is what enables **ARM SVE**, where implementations support any fixed size from 128 to 2048 bits in increments of 128. A 512-bit shape packs 64 `byte`s or 16 `int`s per vector.
- **Targets**: x64 (SSE/AVX via HotSpot C2) and AArch64 (NEON/SVE). RISC-V work exists in the community but is a non-goal for this JEP; C1 compiler support is explicitly out of scope.

## Design goals worth remembering

1. **Reliable compilation** — on capable x64/AArch64 CPUs, C2 *should* emit real vector instructions; that's the contract auto-vectorization can't make.
2. **Graceful degradation** — if the CPU lacks required operations, code still runs correctly (scalar fallback), though performance varies by platform and usage.
3. **No strict floating-point guarantee** — vector FP results may differ from scalar FP results; deviations are documented rather than prevented.
4. **Valhalla alignment** — long-term, `Vector` classes become *value classes* (no object identity), which is why the API stays in incubation: it must wait for Valhalla preview features before promotion to preview status.

## Runtime math libraries

The implementation ships two SIMD math libraries for transcendental functions:

- **SVML** — x64 on Linux and Windows (~1 MB compiled library).
- **SLEEF** — AArch64 and RISC-V on Linux and macOS.

Both are omitted from `jlink` images that exclude the `jdk.incubator.vector` module, so minimal JREs stay small.

## Why it keeps incubating (and what that means for you)

The API has now been incubated across 13 JDK releases without breaking changes — a signal of stability even though the name promises none. If you adopt it: compile and run with `--add-modules jdk.incubator.vector`, expect deprecation warnings, and treat `Float16` as the headline new capability for ML-adjacent numeric code (cryptography, linear algebra, finance are the other named beneficiary domains).

## Status as of December 2026

JDK 28 is in early access: build 26 shipped on 30 November 2026 (Linux x64/AArch64, macOS AArch64, Windows x64), and GA is scheduled for March 2027. JEP 548 was announced on 4 December — *after* the latest EA build — so its `Vector<Float16>` changes land in a subsequent EA build; the current b26 still carries the twelfth-incubator API surface. Per OpenJDK's standard caveat, a recently targeted JEP may not yet appear in the current build.

## Key takeaways

- JDK 28's Vector API round adds **`Vector<Float16>`** (IEEE 754 binary16 lanes) — the first substantive change in a long incubation streak.
- Shapes include a **max-bits shape for ARM SVE** (128–2048 bits, 128-bit increments); x64 maps to SSE/AVX via C2.
- Promotion to preview is gated on **Project Valhalla value classes**; until then it stays incubating with `--add-modules jdk.incubator.vector`.

## References

- [JEP 548: Vector API (Thirteenth Incubator) — full text](https://openjdk.org/jeps/548)
- [OpenJDK JDK 28 Early-Access Builds (build 26, 2026-11-30)](https://jdk.java.net/28/)
- [Inside Java announcement (source article)](https://inside.java/2026/12/04/jep548-target-jdk28/)
- [JEP 537: Vector API (Twelfth Incubator), JDK 27](https://openjdk.org/jeps/537)
- [Project Panama](https://openjdk.org/projects/panama/)
- Companion note: [JEP 540 — Simple JSON API (Incubator) Targeted to JDK 28](explanation-jep-540-simple-json-api-incubator.md)
