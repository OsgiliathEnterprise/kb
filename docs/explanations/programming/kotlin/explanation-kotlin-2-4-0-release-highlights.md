---
title: Kotlin 2.4.0 — Context Parameters Go Stable, Java 26 Support, Swift Package
  Dependencies, Gradle 9.5.0
diataxis: Explanation
domain: programming
topic: kotlin
source: Developpez
source_url: https://jetbrains.developpez.com/actu/389679/La-version-2-4-0-du-langage-de-programmation-Kotlin-est-disponible-avec-la-prise-en-charge-de-Java-26-des-paquets-Swift-en-tant-que-dependances-et-la-compatibilite-avec-Gradle-9-5-0/
date: 2026-12-02
keywords:
- knowledge-base
- kotlin
- programming
- explanations
---
# Kotlin 2.4.0 — Context Parameters Go Stable, Java 26 Support, Swift Package Dependencies, Gradle 9.5.0

Kotlin 2.4.0 was released on 3 June 2026 per JetBrains' official blog; a patch release (2.4.20) followed in September 2026. The Developpez article used as the source for this note is a late report published 2 December 2026, which is why some coverage dates it to early December. Kotlin is a multiplatform, statically typed language with type inference, designed for full interop with Java; the JVM standard library builds on the Java class library. It compiles to JVM, JavaScript (e.g., React front-ends), and native via LLVM (e.g., iOS apps sharing business logic with Android). JetBrains funds development; the Kotlin Foundation protects the brand.

## Headline features by target

**Language core**
- **Context parameters — stable.** The long-running context-receiver mechanism graduates to stability, giving a lightweight alternative to explicit parameter passing for cross-cutting dependencies (DI-style contexts without frameworks).
- Explicit backing fields and several new annotation use-site targets.

**Standard library**
- Stabilized **UUID API** support.
- Sort-order verification support.

**Kotlin/JVM**
- **Java 26 support.**
- Annotations in metadata **enabled by default**.

**Kotlin/Native**
- **Swift packages as dependencies** — Kotlin/Native projects can now consume Swift packages directly, deepening iOS interop beyond manual bridging.
- Updates to Swift export; **GC CMS enabled by default**.

**Kotlin/Wasm**
- Incremental compilation **enabled by default**.
- Support for the **WebAssembly component model**.

**Kotlin/JS**
- Export of value classes.
- ES2015 features in JS code inlining.

**Build tooling**
- **Gradle: compatibility with Gradle 9.5.0.**
- **Maven:** automatic alignment between Java and JVM target versions (the classic `jvmTarget`/`release` mismatch class of errors is handled for you).
- Compiler: more consistent inline-function behaviour when compiling `.klib` files.

## Upgrading

- The latest Kotlin ships inside the latest IntelliJ IDEA and Android Studio — update the IDE and the bundled toolchain follows.
- For build scripts, bump the Kotlin version to `2.4.0`.
- Command-line compiler: download from the GitHub release page.
- Issues go to YouTrack; community help on the Kotlin Slack (invitation required).

## Why it matters

Three of these items are structural rather than incremental: context parameters stabilizing changes how dependency-heavy code is written without a DI framework; Swift packages as first-class dependencies moves Kotlin/Native from "interop with hand-bridged frameworks" toward participating in the Swift ecosystem's package machinery; and Wasm component-model support positions Kotlin for composable WebAssembly components. Combined with Java 26 targeting, 2.4.0 is a broad interop-and-maturity release across all four targets.

## References

- [Kotlin 2.4.0 Released — The JetBrains Blog (3 June 2026)](https://blog.jetbrains.com/kotlin/2026/06/kotlin-2-4-0-released/) — official release announcement
- [Kotlin 2.4.0 disponible — Developpez.com (article dated 2 Dec 2026, late report of the June release)](https://jetbrains.developpez.com/actu/389679/La-version-2-4-0-du-langage-de-programmation-Kotlin-est-disponible-avec-la-prise-en-charge-de-Java-26-des-paquets-Swift-en-tant-que-dependances-et-la-compatibilite-avec-Gradle-9-5-0/)
- [Kotlin GitHub releases (compiler downloads)](https://github.com/JetBrains/kotlin/releases)
