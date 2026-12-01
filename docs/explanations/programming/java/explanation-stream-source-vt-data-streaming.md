---
title: 'Stream-Source: Virtual-Thread-Friendly Data Streaming for the Loom Era'
diataxis: Explanation
domain: programming
topic: java
source: Spring Blog
source_url: https://spring.io/blog/2026/12/01/stream-source-announcement
date: 2026-12-01
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Stream-Source: Virtual-Thread-Friendly Data Streaming for the Loom Era

## Why Blocking Came Back (and What Was Missing)

Project Loom and virtual threads ([JEP 444](https://openjdk.org/jeps/444)) changed the calculus on blocking: Java applications no longer need to be async and non-blocking to scale — simply block, and the JDK handles platform-thread sharing transparently. Spring's current generation has a JDK 17 baseline but recommends JDK 25 (latest LTS), which takes full advantage of Loom, crucially with [JEP 491](https://openjdk.org/jeps/491) on Java 24+ resolving thread pinning in `synchronized` blocks. [JEP 543](https://openjdk.org/jeps/543), Structured Concurrency in Java 28, removes async complexity from source code and stack traces.

But one piece was missing for a Loom-friendly stack: **data streaming**. SSE, LLM tokens, and MCP responses are streams — data streaming is central to AI applications, and Spring AI plus the MCP Java SDK needed the Loom equivalent of Reactive Streams to transition from a reactive to a virtual-thread-friendly stack.

Historically, Java models streaming as push-style callback handlers (WebSocket, messaging). That has two failure modes:

- A direct-invocation implementation where **blocking in the handler stalls the producer**.
- A dedicated-thread implementation that is more complex and potentially inefficient.

The Loom-friendly answer for imperative code is a simple **pull-style consumer loop**: iteration over items from a network with a lifecycle. The consumer loop runs on one thread and is neutral to whether the producer is passive (direct hand-off) or active (independent thread with a hand-off queue). Before stream-source there was no simple standard way to do this — the Structured Concurrency JEP mentions "channels" as a possible future goal, so stream-source is an interim solution with a baseline suitable for applications today.

## The Design: Source, Exchange, SourceTask

[stream-source](https://github.com/spring-projects-experimental/stream-source) (announced 2026-12-01 by Rossen Stoyanchev) is a small library of building blocks for Loom-friendly data streaming. Key design constraints:

- **Not dependent on Spring** — a low-level project like Micrometer or Reactor, with only two dependencies: [JSpecify](https://jspecify.dev/) and [SLF4J](https://www.slf4j.org/).
- Baseline **Java 17**; virtual threads used by default on Java 21+.
- Ships **Reactive Streams adapters** for bridging to/from existing libraries (e.g. JDK HttpClient) and codebases.

`Source` is the central contract — for consumers it defines the receiving loop:

```java
try (Source<String> source = ...) {
    while (source.receiveNext()) {
        String item = source.next();
        // process item
    }
}
```

Use in `try-with-resources` ensures release of underlying resources. `receiveNext()` blocks for the next item, `next()` makes it available; the loop ends when `receiveNext()` returns false or throws. For producers, `Source` is a contract to implement (typically extending `AbstractSource`) and can be decorated with generic capabilities.

Receiving directly from a `Source` couples producer and consumer in sequential processing — if the consumer does I/O after each item, the producer waits until `receiveNext()` is called again. `Exchange` decouples them: it has a **Sink** side to push into and a **Source** side to pull from, with the main implementation using a `BlockingQueue` for hand-off that applies backpressure when producer and consumer rates diverge. `SourceTask` wires this up — it starts a producer task on a background thread pushing into an `Exchange` while the consumer receives from it:

```java
Source<String> sseSource = ...;
SourceTask<String> sourceTask = SourceTask.fromSource(sseSource);

try (Source<String> source = sourceTask.start()) {
    while (source.receiveNext()) {
        String item = source.next();
        // process item
    }
}
```

![Diagram 1 — explanation-stream-source-vt-data-streaming](explanation-stream-source-vt-data-streaming-excalidraw-1.svg)

## Roadmap and Ecosystem Positioning

- **Version 0.8.0** available at announcement (2026-12-01); milestone phase begins early 2027, **1.0 GA in May 2027**.
- **Spring AI 3.0** and the **MCP Java SDK** plan to build on stream-source for their streaming API needs (GA May 2027; follow-up Spring AI announcement expected around Dec 3, 2026).
- **Spring Framework 7.2** will feature stream-source support in November 2027; experimental SSE support for `RestClient` lives in [stream-source-spring-extensions](https://github.com/spring-projects-experimental/stream-source-spring-extensions).
- When the JDK ships a proposal for "channels" (mentioned in the Structured Concurrency JEP), the project will adapt accordingly — stream-source is explicitly an interim standard, not a permanent one.

## Relevance to Our Domain

This is the missing piece of the post-Loom Java stack: Spring MVC and WebFlux are separate stacks (blocking vs non-blocking), and virtual threads made the blocking stack mainstream again without rewrites. For AI applications specifically — where SSE, LLM token streams, and MCP responses dominate traffic — stream-source replaces push-callback/Reactive-Streams modeling with an imperative pull loop that is neutral to producer threading. If you maintain reactive streaming code (see our WebFlux notes) in the Spring ecosystem, watch the Reactive Streams adapters: they are the bridge that lets existing Flux-based pipelines coexist with VT-native consumers during the transition.

## References

- [Spring Blog: Introducing Stream-Source: Virtual-Thread Friendly Data Streaming](https://spring.io/blog/2026/12/01/stream-source-announcement)
- [stream-source GitHub repository](https://github.com/spring-projects-experimental/stream-source)
- [stream-source DESIGN doc](https://github.com/spring-projects-experimental/stream-source/blob/main/DESIGN.md)
- [stream-source FAQ](https://github.com/spring-projects-experimental/stream-source/blob/main/FAQ.md)
- [MCP Java SDK issue #778 — reactive to VT-friendly stack transition](https://github.com/modelcontextprotocol/java-sdk/issues/778)
- [JEP 444: Virtual Threads](https://openjdk.org/jeps/444) · [JEP 491: Synchronized Pinning of Carrier Thread](https://openjdk.org/jeps/491) · [JEP 543: Structured Concurrency](https://openjdk.org/jeps/543)
