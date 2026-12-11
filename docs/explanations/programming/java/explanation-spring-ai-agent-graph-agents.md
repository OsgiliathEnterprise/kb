---
title: 'Spring AI Agent: Type-Safe Graph Agents for the JVM (ModelGraphAgent, Checkpoints,
  A2A)'
diataxis: Explanation
domain: programming
topic: java
source: Developpez
source_url: https://spring.io/blog/2026/12/03/spring-ai-agent-announcement/
date: '2026-12-11'
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Spring AI Agent: Type-Safe Graph Agents for the JVM

## Overview
**Spring AI Agent** (announced 3 Dec 2026, promoted via JetBrains on 9–10 Dec) is an incubating project in `spring-projects-experimental/spring-ai-agent` that adds agentic foundations to **Spring AI 2.1**, co-developed by the Spring team and JetBrains (extending their Kotlin-for-Spring partnership; Koog design principles: type safety, fault tolerance, predictable execution). Planned: merge into **Spring AI 3.0 in May 2027**. Dependency:

```xml
<dependency>
  <groupId>org.springframework.experimental.ai</groupId>
  <artifactId>spring-ai-agent</artifactId>
  <version>0.8.0</version>
</dependency>
```

## Core abstractions
- **`Agent<I, O>`**: type-safe agent contract over domain types (Java records / Kotlin data classes), sync or async. `ChatClientAgent` exposes an existing `ChatClient` as an `Agent<String, O>`.
- **`ModelGraphAgent`**: a single model plus a graph as its **harness** — nodes are model calls, tool executions, plain functions, or whole subagents; edges decide what happens next. Contrast `GraphAgent`: model-less, for multi-agent workflow orchestration. Same `Node`/`Graph`/`ExecutionContext`/features at both scales.
- **The conversation is a side channel**: edges carry **business types**, not chat messages; the model conversation lives in `ExecutionContext.getConversation()`. Callers never see prompts.
- **Compiler-checked wiring**: nodes/edges are typed (`Node<I, O>`), so connecting a `Forecast` to a node expecting `Approval` is a **compile error**. Cycles allowed (the tool loop is itself a 3-node graph: send input → execute tool → send result) bounded by an **iteration budget (default 100 node executions**, subgraphs/subagents included) — runaway loops end with an error, not a bill.
- **`ToolCallLoop` scaffolding**: the common tool-loop graph doesn't have to be hand-wired — `ToolCallLoop.builder().inputType(Trip.class, trip -> "…prompt…").outputType(Forecast.class).build()` produces the typed `Graph<I, O>`, which `ModelGraphAgent.builder(graph, chatModel).tools(...).instructions(...)` wraps with a model.
- **Three composition modes**: `AgentNodes.subgraph(name, graph)` (same agent: shares model/tools/conversation), `AgentNodes.subAgent(name, agent)` (separate agent, own model and conversation propagation), `AgentTools.asToolCallback(agent)` (agent exposed as a tool the model may invoke).
- **Storage vs attributes**: typed `Key<T>` storage holds run-produced state (serialized to JSON, checkpointed); attributes are handed to the run (tenant, trace id), immutable, inherited, not serialized.

## Durability and human-in-the-loop
**`CheckpointFeature`** installs a node interceptor that saves run position, conversation, and storage after each completed node:
- Crash → rerun with the same run id resumes after the last completed node; completed model calls/tools are **not re-executed**. Edge conditions must therefore be **pure functions of node output**.
- `AgentNodes.interrupt(..)` pauses the run awaiting a human answer — minutes or days, surviving app restarts with a durable store; resume continues from the checkpoint, not from scratch:

```java
try { agent.result(new Trip("Lisbon", 4)); }
catch (InteractionRequiredException ex) {
  PackingList list = agent.resumeResult(ex.getRunId(), new Approval(true, "Looks good")).output();
}
```

## Concurrency and extensibility
- **Imperative streaming `Source<T>` on virtual threads** — consume events in a plain loop, no reactive pipelines required (Reactive Streams adapters available, Kotlin Flow planned).
- `AgentNodes.parallel(..)` runs branches on nested contexts (virtual threads on Java 21+), each with a **forked conversation** never merged back; completion is a `SelectionPolicy` (all / first-success-cancel-rest / quorum-with-timeout / custom). Parallel nodes are **atomic for resume**.
- **`ExecutionPipeline` features**: hooks (run boundaries), interceptors (wrap node/model/tool calls — retry, skip, rewrite), async listeners (tracing/metrics, cannot disturb the run). Cross-cutting concerns stay out of the graph.
- **Enterprise**: subgraphs/subagents + built-in **A2A protocol** support; agent lives inside your Spring Boot app and calls existing services directly. Kotlin gets a first-day idiomatic **DSL** (`modelGraphAgent<I,O> { ... start then loop then guardrail ... }`) with compile-time null-safety; a Kotlin agent can sit inside a Java codebase in the same build pipeline.

## Interpretation
This is the JVM answer to LangGraph-style agent harnesses, but with two differentiators: (1) **type-checked wiring** moves orchestration errors from production to compile time — the framework's pitch that agents should be as testable as services (every node unit-testable in isolation); (2) **durability as a framework feature** rather than per-agent plumbing, making days-long human-in-the-loop pauses an infrastructure property. The honest caveat from the Spring post itself: if control flow isn't the hard part, ordinary code calling a model remains simpler.

## References
- Announcement: [Spring Blog — Introducing Spring AI Agent](https://spring.io/blog/2026/12/03/spring-ai-agent-announcement/)
- Deep dive: [Spring Blog — Inside ModelGraphAgent](https://spring.io/blog/2026/12/09/spring-ai-modelgraphagent/)
- Repo: [spring-projects-experimental/spring-ai-agent](https://github.com/spring-projects-experimental/spring-ai-agent) (+ DESIGN.md)
- JetBrains view: [Spring AI Agent for Java and Kotlin](https://blog.jetbrains.com/kotlin/2026/12/spring-ai-agent-for-java-and-kotlin-the-next-step-in-the-jetbrains-spring-partnership/)
- Related in vault: `programming/java/explanation-spring-ai-2-1-mcp-modern-decision-models-session-api.md`, `ai-machine-learning/agent-architecture/`
