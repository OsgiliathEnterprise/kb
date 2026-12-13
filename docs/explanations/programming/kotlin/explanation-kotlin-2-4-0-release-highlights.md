---
title: Kotlin 2.4.0 — Context Parameters Go Stable, Java 26 Support, Swift Package
  Dependencies, Gradle 9.5.0
diataxis: Explanation
domain: programming
topic: kotlin
source: Developpez
source_url: https://jetbrains.developpez.com/actu/389679/La-version-2-4-0-du-langage-de-programmation-Kotlin-est-disponible-avec-la-prise-en-charge-de-Java-26-des-paquets-Swift-en-tant-que-dependances-et-la-compatibilite-avec-Gradle-9-5-0/
date: 2026-12-03
keywords:
- knowledge-base
- kotlin
- programming
- explanations
---
# Kotlin 2.4.0 — Context Parameters Go Stable, Java 26 Support, Swift Package Dependencies, Gradle 9.5.0

Kotlin 2.4.0 was announced on 3 June 2026 in JetBrains' official blog post; kotlinlang.org's release history lists the GA date as 14 July 2026, so coverage dates vary between early June and mid-July depending on source. Patch releases followed: **2.4.10**, **2.4.20** (7 September 2026), and **2.4.21** (8 October 2026). As of 3 December 2026 the current release is actually **Kotlin 2.5.0** (released 2 December 2026), so 2.4.x is now the previous stable line — this note documents the 2.4.0 feature set, not the latest compiler. The Developpez article used as the source for this note is a late report published 2 December 2026, which is why some coverage dates it to early December. Kotlin is a multiplatform, statically typed language with type inference, designed for full interop with Java; the JVM standard library builds on the Java class library. It compiles to JVM, JavaScript (e.g., React front-ends), and native via LLVM (e.g., iOS apps sharing business logic with Android). JetBrains funds development; the Kotlin Foundation protects the brand.

## Headline features by target

**Language core**
- **Context parameters — stable.** The long-running context-receiver mechanism graduates to stability, giving a lightweight alternative to explicit parameter passing for cross-cutting dependencies (DI-style contexts without frameworks). Stable *except* context arguments and callable references, which remain experimental.
- Explicit backing fields and several new annotation use-site targets — including the `@all` meta-target for properties and new defaulting rules when no use-site target is specified.
- No more deprecation warnings on the last segment of import directives (KT-30155): importing a deprecated class no longer re-warns at the import line.

**Standard library**
- Stabilized **UUID API** support in the common stdlib.
- Sort-order verification support.
- New JVM API for converting unsigned integers to `BigInteger`.

**Kotlin/JVM**
- **Java 26 support.**
- Annotations in metadata **enabled by default**.

**Kotlin/Native**
- **Swift packages as dependencies** — Kotlin/Native projects can now consume Swift packages directly, deepening iOS interop beyond manual bridging.
- **Swift export goes Alpha** with improved concurrency support; updates to Swift export.
- **GC CMS enabled by default.**

**Kotlin/Wasm**
- Incremental compilation **enabled by default**.
- Support for the **WebAssembly component model**.

**Kotlin/JS**
- Export of value classes (to JavaScript/TypeScript).
- ES2015 features in JS code inlining.

**Build tooling**
- **Gradle: compatibility with Gradle 9.5.0.**
- **Maven:** automatic alignment between Java and JVM target versions (the classic `jvmTarget`/`release` mismatch class of errors is handled for you); **Maven Toolchains support**.
- Compiler: more consistent inline-function behaviour when compiling `.klib` files.

**New experimental features (2.4.0)**
- Explicit context arguments for context parameters — resolves overload ambiguity introduced by the 2.3.20 change to context-parameter overload resolution.
- Support for collection literals.
- Improved compile-time constants.
- Improved unused-result checks for higher-order functions.
- New `@IntroducedAt` annotation to generate version-based overloads for optional parameters.
- New map fallback functions to distinguish `null` values from missing keys.
- WebAssembly Component Model support (see Kotlin/Wasm above).

## Upgrading

- The latest Kotlin ships inside the latest IntelliJ IDEA and Android Studio — update the IDE and the bundled toolchain follows. As of 3 December 2026 that means **2.5.0**.
- For build scripts targeting this release line, bump the Kotlin version to `2.4.0` (or the newest 2.4.x patch — **2.4.21** as of October 2026) if you need the features documented here; otherwise use 2.5.0.
- Command-line compiler: download from the GitHub release page.
- Issues go to YouTrack; community help on the Kotlin Slack (invitation required).

## Why it matters

Three of these items are structural rather than incremental: context parameters stabilizing changes how dependency-heavy code is written without a DI framework; Swift packages as first-class dependencies moves Kotlin/Native from "interop with hand-bridged frameworks" toward participating in the Swift ecosystem's package machinery; and Wasm component-model support positions Kotlin for composable WebAssembly components. Combined with Java 26 targeting, 2.4.0 is a broad interop-and-maturity release across all four targets.

## References

- [Kotlin 2.4.0 Released — The JetBrains Blog (3 June 2026)](https://blog.jetbrains.com/kotlin/2026/06/kotlin-2-4-0-released/) — official release announcement
- [What's new in Kotlin 2.4.0 — Kotlin Documentation](https://kotlinlang.org/docs/whatsnew24.html) — full feature list, stable vs experimental (release history lists GA 14 July 2026)
- [Kotlin 2.4.21 release tag — GitHub](https://github.com/JetBrains/kotlin/releases/tag/v2.4.21) — latest 2.4.x patch (8 October 2026)
- [Kotlin 2.5.0 Released — The JetBrains Blog (2 December 2026)](https://blog.jetbrains.com/kotlin/2026/12/kotlin-2-5-0-released/) — current release, supersedes 2.4.x
- [Kotlin 2.4.0 disponible — Developpez.com (article dated 2 Dec 2026, late report of the June release)](https://jetbrains.developpez.com/actu/389679/La-version-2-4-0-du-langage-de-programmation-Kotlin-est-disponible-avec-la-prise-en-charge-de-Java-26-des-paquets-Swift-en-tant-que-dependances-et-la-compatibilite-avec-Gradle-9-5-0/)
- [Kotlin GitHub releases (compiler downloads)](https://github.com/JetBrains/kotlin/releases)
