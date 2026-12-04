---
title: Spring AI Agent — Type-Safe Agentic Foundations for Java and Kotlin (Agent<I,O>,
  Graphs, stream-source)
diataxis: Explanation
domain: programming
topic: java
source: Spring Blog
source_url: https://spring.io/blog/2026-12-03/spring-ai-agent-announcement
date: 2026-12-04
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Spring AI Agent — Type-Safe Agentic Foundations for Java and Kotlin (Agent&lt;I,O>, Graphs, stream-source)

Announced 3 December 2026 by the Spring AI team: **Spring AI Agent** is a new set of modules built on Spring AI 2.1 that brings type-safe agentic foundations to Java and Kotlin. The project is incubating in [spring-projects-experimental/spring-ai-agent](https://github.com/spring-projects-experimental/spring-ai-agent) for the next few months, with a planned merge into Spring AI proper as part of **Spring AI 3.0 (May 2027)**.

## Positioning: agent = model + harness

Spring AI already lets you build an agent with `ChatClient`; Spring AI 2.1 added session memory with compaction, tool call confirmation, and reasoning that survives round trips to the model. Spring AI Agent layers on top:

- foundations designed for **any kind of agent**,
- a new way to build and orchestrate agents with **type-safe graphs**,
- enterprise-grade features such as **durability**,
- interoperability with the [A2A protocol](https://a2a-protocol.org/latest/).

### JetBrains collaboration

The design principles — type-safety and composability through graph-based workflows — overlap heavily with JetBrains' agentic framework [Koog](https://docs.koog.ai/). The Spring AI and JetBrains teams are now working together; Spring AI Agent draws on Koog's design and extends it for both Java and Kotlin developers.

## The Agent&lt;I, O> abstraction

A new `Agent<I, O>` interface exposes any agent synchronously or asynchronously. `I` and `O` are typically Java records or Kotlin data classes (or just `String`):

```java
// Synchronous, wait for the result
AgentRunResult<O> result(I input);
<R> AgentRunResult<O> resumeResult(RunIdentification id, R answer);

// Asynchronous, returns immediately
AgentRun<O> run(I input);
<R> AgentRun<O> resumeRun(RunIdentification id, R answer);
```

`ChatClientAgent` wraps an existing `ChatClient` as an `Agent<String, O>` (using structured output when `O` is not `String`). The interop works in both directions — a plain `ChatClient` can use any `Agent<I, O>` as a tool the model decides to invoke:

```java
Agent<String, String> weatherAgent = ChatClientAgent.builder(weatherClient)
    .name("weather").description("Answers weather questions").build();
ChatClient client = ChatClient.builder(chatModel)
    .defaultTools(AgentTools.asToolCallback(weatherAgent))
    .build();
```

## Virtual-thread-friendly streaming via stream-source

Spring AI Agent is the first Spring project built on **stream-source**, a new Spring library that supports streaming imperatively and uses virtual threads underneath when available (falling back to a platform thread pool on e.g. Java 17). You no longer need Reactive to get a streaming API with backpressure:

```java
try (AgentRun<String> run = agent.run("Weather in Paris?")) {
    Source<AgentEvent> events = run.events();
    while (events.receiveNext()) {   // blocks; cheap on a virtual thread
        if (events.next() instanceof ModelFrameEvent(_, TextDelta(var text))) {
            IO.print(text);
        }
    }
}
```

The event channel is an observation channel for following a run as it happens. Adapters convert `Source<T>` to Reactive Streams `Publisher<T>` and back, so Reactor `Flux`/`Mono` or `WebClient` remain available. Plan: in Spring AI 3.0 the same model applies to all APIs, removing the mandatory Reactor dependency (still supporting Java 17/21).

## ModelGraphAgent — compose an agent as a type-safe graph

As an alternative to `ChatClient`, `ModelGraphAgent` composes an agent as a graph mixing model calls and tool calls (as reusable subgraphs) with deterministic steps such as guardrails or human-in-the-loop interrupts. It processes **complete outputs** only — a guardrail node applies to the run's output, not to text already streamed:

```java
var loop = AgentNodes.subgraph("toolCallLoop", ToolCallLoop.builder()
    .inputType(ResearchRequest.class, r -> "Research %s over the next %d months"
        .formatted(r.ticker(), r.horizonMonths()))
    .outputType(Report.class).build());
var guardrail = Node.builder("guardrail").inputType(Report.class)
    .outputType(Review.class).action(Compliance::review).build();
var approve = AgentNodes.interrupt("approve", Review.class, Report.class,
    review -> "Approve this report? " + review.issues());

var graph = Graph.builder()
    .inputType(ResearchRequest.class).outputType(Report.class)
    .build(g -> g.edge(g.start, loop).edge(loop, guardrail)
        .edge(guardrail, g.end, Review::isClean, Review::report)
        .conditionalEdge(guardrail, approve, Review::isFlagged)
        .edge(approve, g.end));

var agent = ModelGraphAgent.builder(graph, chatModel)
    .instructions("You are a financial research assistant").tools(new MarketDataTools()).build();
```

Every node and edge is type-safe (`loop` is inferred as `Node<ResearchRequest, Report>`), so the compiler catches mismatches before runtime. Kotlin gets first-class support via dedicated extensions and DSLs (`start then loop then guardrail`, `transformingEdge(...)`, etc.).

## GraphAgent — orchestrating multiple subagents

`GraphAgent` uses the same graph model to orchestrate several agents, each a node in the graph. In the announcement's example, a `triage` agent structures a cancelled-flight message into a `Disruption`, then three rebooking agents (own flights / partners / rail) run **in parallel**; `SelectionPolicy.first().withTimeout(30s)` keeps the first option found and cancels the others:

```java
Node<Disruption, Option> rebook = AgentNodes.parallel("rebook",
    List.of(AgentNodes.subAgent("flights", flights), AgentNodes.subAgent("partners", partners),
        AgentNodes.subAgent("rail", rail)),
    SelectionPolicy.<Option>first().withTimeout(Duration.ofSeconds(30)),
    options -> options.stream().filter(Objects::nonNull).findFirst().orElseThrow(), Option.class);

var graph = Graph.sequence(AgentNodes.subAgent("triage", triage)).then(rebook).build();
var agent = GraphAgent.builder(graph).build();
```

Key orchestration properties:

- Each subagent can have its own model, tools, instructions and permissions — **least privilege per agent**.
- In a graph the next agent is chosen **deterministically**; when an agent is used as a tool, the *model* makes that choice.
- `SelectionPolicy` variants: `first()`, `all()`, `firstMatching(..)`, `atLeast(n, timeout)`.
- `ExecutionContextPropagation` controls what a subagent sees and returns: default `DELEGATED` (request/answer added to the parent conversation) vs `FORKED` for parallel branches (each works on a copy, returns only its output).

## Enterprise features: hooks, interceptors, listeners, durability

A `Feature` plugs into the agent pipeline through three mechanisms, and features installed on the top-level agent apply to every subagent:

- **Hooks** (synchronous): run at run boundaries — start, completion, failure, interruption.
- **Interceptors** (synchronous): wrap model calls, tool calls, nodes and conversation updates to modify, retry or skip them.
- **Listeners** (asynchronous): observe typed events or trigger long-running tasks.

Durability ships as two features:

- `SessionFeature` — integrates with Spring AI Session for conversation memory with compaction.
- `CheckpointFeature` — lets a run resume after a crash *or* after waiting for human input; in-memory and file checkpoint stores are provided out of the box.

## What to watch

- Incubating now (experimental repo); API churn is expected before the Spring AI 3.0 merge (May 2027).
- The virtual-thread/stream-source direction suggests Reactor becomes optional across Spring AI — relevant for any team standardizing on MVC + `RestClient` with Java 21/25.
- Follow-up post by Eric Bottard is promised on the graph-based capabilities in depth.

## References

- [Introducing Spring AI Agent: Type-Safe Agentic Foundations for Java and Kotlin (Spring Blog, Dec 3, 2026)](https://spring.io/blog/2026-12-03/spring-ai-agent-announcement)
- [spring-projects-experimental/spring-ai-agent (GitHub)](https://github.com/spring-projects-experimental/spring-ai-agent)
- [JetBrains: Spring AI Agent for Java and Kotlin — the next step in the JetBrains–Spring partnership](https://blog.jetbrains.com/kotlin/2026/12/spring-ai-agent-for-java-and-kotlin-the-next-step-in-the-jetbrains-spring-partnership/)
- [Koog documentation (JetBrains)](https://docs.koog.ai/)
- [A2A protocol](https://a2a-protocol.org/latest/)
