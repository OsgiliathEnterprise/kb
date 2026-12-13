---
title: 'JDK 28 Feature Landscape at Ramp-Down (December 2026): What Is Final, Preview,
  and Incubating'
diataxis: Explanation
domain: programming
topic: java
source: inside java
source_url: https://inside.java/newscast/118/
date: 2026-12-06
keywords:
- knowledge-base
- java
- programming
- explanations
---
# JDK 28 Feature Landscape at Ramp-Down (December 2026): What Is Final, Preview, and Incubating

JDK 28 entered **ramp-down phase 1** in early December 2026 — the feature set is **frozen**. Nicolai Parlog's Newscast #118 is the first complete tour. This note is the map; deep dives on individual JEPs live next to it (`explanation-jep-540-simple-json-api-incubator.md`, `explanation-jep-548-vector-api-thirteenth-incubator-jdk28.md`, and in `../Java-Fundamentals/explanation-jdk-28-value-classes-preview.md`).

## Finalized (no flag needed at GA)

| JEP | Feature | Why it matters |
| --- | --- | --- |
| **542** | **PEM API** | First-class encode/decode of PEM (RFC 7468 labels) in the JDK — the last excuse for hand-rolled Base64 header parsing in TLS/keys tooling. Finalized after its Java 25 preview (IJN #93). |
| **543** | **Structured Concurrency** (`StructuredTaskScope`) | Loom-era replacement for ad-hoc thread trees: a scope joins/cancels all children as a unit, failure propagation is the parent's job. Final means the `try-with-resources` + `join`/`shutdownOnSubfailure` shapes are now API-stable. |
| **544** | **AOT code compilation** (Project Leyden) | Ahead-of-time *code* cache (beyond CDS's class/metadata cache): training run records profiles, AOT-compiled code reloads at startup — the "fast startup without GraalVM native-image" track. |
| **545 / 546** | **ZGC improvements** | Continues the adaptive/automated heap-sizing line (IJN #117) — ZGC adjusts heap reservation from observed allocation instead of static `-Xmx` tuning. |
| **535** | **Performance improvements** | The standing JDK-N performance umbrella (follows the JDK 25 pattern). |

## Previews (run with `--enable-preview`, semantics may still change)

| JEP | Feature | One-line consequence |
| --- | --- | --- |
| **401** | **Value Classes** (Valhalla) | ~30 JDK classes (`Integer`, `Optional`, `LocalDate`, `Record`, …) lose identity under preview: `==` compares by value, `synchronize`/weak refs/reflective field access rejected. The single biggest semantic change — see the dedicated note. |
| **539** | **Strict Field Initialization** (JVM) | Bytecode verifier requires value-class fields initialized in the early construction phase; the enabler for JEP 401's record rules. |
| **547** | **Lazy Constants** | `Stable`-style lazily-initialized constant fields — cached singletons without the `volatile`/holder idiom cost. |

## Incubating (`--add-modules jdk.incubator.*`)

| JEP | Feature | Status detail |
| --- | --- | --- |
| **540** | **Simple JSON API** (`jdk.incubator.json`) | Sealed `JsonValue` hierarchy, strict RFC 8259 parser; no databinding/streaming by design. |
| **548** | **Vector API**, 13th incubator | `Vector<Float16>` (IEEE 754 binary16) is the headline; ARM SVE shape support; promotion gated on Valhalla. |

## Withdrawn / interlude

- **JEP 541** made the Amber interlude — but **primitive patterns were withdrawn** from the Amber scope (amber-spec-experts thread), so no `int i:`-style pattern matching in this cycle. When reading late-2026 Amber speculation, discount it.

## Quality Outreach update (Dec 8, 2026 — David Delabassee)

New details from the final 2026 OpenJDK Quality Outreach newsletter, on top of Newscast #118:

- **GA date confirmed: March 9, 2027**; JDK 28 is in Rampdown Phase One — feature set frozen, only low-risk enhancements considered.
- **Value classes (JEP 401) compatibility guidance**: with preview enabled, **30 JDK classes become value classes** (incl. `Integer`, `Double`) — existing code picks them up with *no source changes*. Expect three change classes: (1) expected identity-vs-value semantic differences, (2) **new compilation errors in existing record constructors**, (3) unexpected JDK behavior → report to valhalla-dev. Recommended: **two separate build/test runs, preview disabled and enabled**. With previews off (the default) the JDK should behave exactly as before — any difference there is itself a bug worth filing.
- **Primitive patterns preview discontinued** (was previewed since JEP 455, JDK 23): source using them no longer compiles in ea 27+; refactor required.
- **jlink `--strip-debug` now removes external native debug files** from the runtime image (previously copied in for JDKs built with `--with-native-debug-symbols=external`). Default release builds unaffected.
- **New jlink `security-properties` plugin**: `--security-properties=filename` supplies a properties file that updates/appends entries in the image's `conf/security/java.security` — custom runtime security configuration without post-hoc image surgery.
- **jlink hardening watch-list** (all reported by the Byte Buddy team): JDK-8392531 (nondeterministic `lib/modules` per run), JDK-8390284 (`javac --patch-module` ignores automatic-module exports), JDK-8390505 (jlink not thread-safe via `ToolProvider` API) — relevant if you script jlink in Gradle/Maven plugins.
- The integrated-JEP list in the outreach matches the table above; note the outreach labels **535 as "Shenandoah GC: Generational Mode by Default"** and **541 as "Deprecate the macOS/x64 Port for Removal"** — worth re-checking against the JEP index before quoting numbers in a planning doc. Other notable build changes: hybrid TLS key exchange provider support (JDK-8385968), ML-DSA performance work (JDK-8381223), `X509Certificate` Instant-returning methods (JDK-8377979), PKCS12 default MAC → PBMAC1 (JDK-8370245).

## Planning implications

- **GA target: March 2027** — JDK 28 is *not* an LTS by the every-2-LTS rhythm (JDK 25 was the 2025 LTS; JDK 29 is the expected 2027 LTS candidate). For adoption strategy see `howto-plan-java-version-adoption-with-lts-cycle.md`.
- Try **JDK 28 EA builds at jdk.java.net/28** now: preview semantics (esp. value classes + record early-construction compile errors) are the highest-risk items for libraries; run your suite with preview both **off and on**.
- Leyden AOT (544) + ZGC heap sizing (545/546) together are the server-side headline: faster startup *and* less heap-tuning — worth benchmarking for containerized services before the next platform decision.

## References

- [OpenJDK Quality Outreach — JDK 28 Rampdown, Value Classes, and More Heads-up (David Delabassee, Dec 8, 2026)](https://inside.java/2026/12/09/quality-heads-up/)
- [Everything Great in JDK 28 — Inside Java Newscast #118 (Nicolai Parlog, Dec 5, 2026)](https://inside.java/newscast/118/)
- [JDK 28 early-access builds](https://jdk.java.net/28/)
- JEP index: [542](https://openjdk.org/jeps/542), [543](https://openjdk.org/jeps/543), [544](https://openjdk.org/jeps/544), [545](https://openjdk.org/jeps/545), [546](https://openjdk.org/jeps/546), [535](https://openjdk.org/jeps/535), [401](https://openjdk.org/jeps/401), [539](https://openjdk.org/jeps/539), [547](https://openjdk.org/jeps/547), [540](https://openjdk.org/jeps/540), [548](https://openjdk.org/jeps/548)
- Related in this vault: [JDK 28 Value Classes Preview (JEP 401)](explanation-jdk-28-value-classes-preview.md), [JEP 540 Simple JSON API](explanation-jep-540-simple-json-api-incubator.md), [JEP 548 Vector API](explanation-jep-548-vector-api-thirteenth-incubator-jdk28.md)
