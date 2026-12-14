---
title: 'Project Leyden: AOT Training Runs, JEP 483/514/515, and the Road to Ahead-of-Time
  JIT Code'
diataxis: Explanation
domain: programming
topic: java
source: inside java
source_url: https://inside.java/2026/12/14/training-java-ahead-of-time-updates/
date: 2026-12-14
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Project Leyden: AOT Training Runs, JEP 483/514/515, and the Road to Ahead-of-Time JIT Code

Project Leyden improves Java **startup and warmup** by shifting work out of the critical path to peak performance. The mechanism is not static analysis (Rice's theorem: a complicated enough program defeats any static analysis) but **dynamic observation**: run the application under observation, discover what it actually loads and compiles, and persist that knowledge for later production runs.

> Key takeaway from Dan Heidinga's JavaOne 2026 update: *"Invest in your training today."* The JVM team owns the complexity of what to cache; application teams own **producing good training runs**.

## Why not static analysis?

Java's dynamism (reflection, class loaders, late linking) makes whole-program static analysis unreliable. Instead, Leyden leans on HotSpot's own profiling machinery: "the best proxy for your application is your application." A **training run** is any execution that exercises the startup/warmup code paths under observation — production traffic, or a small driver program / integration test run at build time.

## The three-phase workflow (JDK 24, JEP 483 — AOT class loading & linking)

```bash
# 1. Training run: record observations
java -XX:AOTMode=record -XX:AOTConfiguration=app.conf -jar app.jar

# 2. Assembly: build the cache (does NOT run the application)
java -XX:AOTMode=create -XX:AOTConfiguration=app.conf -XX:AOTCache=app.aot -jar app.jar

# 3. Production: use the cache
java -XX:AOTCache=app.aot -jar app.jar
```

Small microservice getting-started apps gain the most (class loading/linking dominates their startup); Spring Boot PetClinic gains less on JDK 24 because a smaller fraction of its startup is class loading.

## The two-phase workflow (JDK 25, JEP 515 + JEP 514)

JEP 515 adds **AOT method profiling**; JEP 514 ships command-line ergonomics:

```bash
# Training run — assembly becomes implicit (a second JVM is launched at end of training)
java -XX:AOTCacheOutput=app.aot -jar app.jar

# Production run
java -XX:AOTCache=app.aot -jar app.jar
```

Both workflows remain supported. On JDK 25, Spring Boot EAr M3 reaches peak throughput noticeably earlier with an AOT cache, especially in constrained environments, because profiling work no longer competes with serving traffic.

## TrainingData, not just exit profiles

Naively scraping `MethodData` objects at JVM exit gives the *wrong world view*: at exit, the set of loaded/initialized classes, resolved constant-pool entries, and compiled methods differs from what existed **during startup/warmup** — leading to worse compilation decisions.

Instead the JVM records **TrainingData** per compilation (C1 and C2 each generate a unique set):

- the profile data *at the time of the compile*, and
- the questions the JIT asked the runtime during that compile, intercepted at HotSpot's **CI (compiler interface)** boundary.

TrainingData may be gated on class-initialization dependencies: using a C2 compile's data before its assumed-initialized classes are initialized causes deopts, worse code, and extra uncommon traps.

### The "lukewarm methods" problem

Methods that accumulated invocations during training but never got compiled are *lukewarm. Replaying their raw counts in production would trip tiered-compilation thresholds prematurely and flood the compilation queue with low-value work. Leyden's principle: **start applying regular tiered compilation policy in production where training left off** — a method seen ~100 times in training must reach ~100 more invocations in production before it becomes compile-eligible again.

## Pipeline / open problems

- **AOT-compiled code JEP**: first version "when it's ready"; then policy/heuristics tuning for AOT↔JIT transitions and closing remaining perf gaps.
- **Cache portability**: AOT code is micro-architecture sensitive (JIT compiles for *this* machine); work is underway to make caches usable across nearby CPU generations.
- **User-defined class loaders**: today AOT covers the bootstrap/platform/app loaders (deterministic, known classpath); extending transparently to well-behaved `URLClassLoader` subclasses that set their classpath up front.
- **Iterative training**: use a cache as both input and output — framework authors ship a pre-trained cache (frameworks change less often than apps), users train the last application-specific mile. Caches still require byte-identical jars.
- **Operational constraints**: training must match deployment hardware (you cannot train on x86 and deploy on ARM); treat the `.aot` cache like any deployable artifact (versioning, access control).

## References

- [Training Java: Ahead of Time Updates from Project Leyden — Inside Java (Dan Heidinga, 2026-12-14)](https://inside.java/2026/12/14/training-java-ahead-of-time-updates/)
- [Talk video: JavaOne 2026, Dan Heidinga](https://www.youtube.com/watch?v=bm-x0COi5nc)
- [JavaOne 2026 slides (JCP)](https://jcp.org/aboutJava/communityprocess/ec-public/materials/2026-03-20/JavaOne-2026-Leyden-v1.pdf)
- Related in KB: [explanation-java-next-roadmap-leyden-babylon-detroit.md](explanation-java-next-roadmap-leyden-babylon-detroit.md), [explanation-jdk-27-stop-the-world-gc-changes.md](explanation-jdk-27-stop-the-world-gc-changes.md)
