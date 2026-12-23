---
title: 'Spring AI Agent: Type-Safe Graph Harness, Checkpoints, Streaming, and A2A'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: Spring Blog
source_url: https://spring.io/blog/2026/12/09/spring-ai-modelgraphagent
date: 2026-12-23
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Spring AI Agent: ModelGraphAgent as a Typed Graph Harness Around a Model

Deep-dive by Eric Bottard (Spring team) into the incubating **spring-projects-experimental/spring-ai-agent** project: an agentic abstraction slated to merge into Spring AI 3.0. The core claim: **a typed graph is the right foundation for an agent harness** — and the *same* graph primitives describe both a multi-agent workflow and the inside of a single model loop, so "zooming in teaches you nothing new, and zooming out neither."

## Why a graph instead of a model-in-a-loop

A plain agent is "a model in a loop": answer or ask for tools, run them, repeat. That is exactly right for open-ended problems, but every control requirement ("always run this tool first", "check the final answer", "get human approval before side effects", "use a cheaper model for this stage") becomes *a request you make to the model and hope for the best*. A graph turns the shape of the work into something written down, which buys three concrete things:

- **Wiring checked by the compiler** — nodes and edges are typed (`Node<I, O>`, `Graph<I, O>`); connecting a `Forecast` output to an `Approval` input is a compile error, not a production surprise.
- **A natural unit of progress** — the boundary between two nodes is where state is saved, a run pauses for a human, an event is emitted, or a run resumes after a failure.
- **A structure you can see** — the graph is data as much as code: drawable, reviewable, discussable.

Honest caveat from the author: if control flow is *not* the hard part of your problem, plain code calling a model is simpler and should be preferred.

## Two scales, one model

- **Large scale — workflow**: a `GraphAgent` (no model of its own, only nodes) orchestrates several agents; each step is an agent with its own model and tools, and the graph decides order, branches, and parallelism.
- **Small scale — harness**: a `ModelGraphAgent` owns a model and its tools; the graph decides every model call and every tool execution (tool loop, answer validation, human question).

Both use the same `Node`, `Graph`, execution context, and feature mechanisms — a workflow step can be a subagent, whose steps include a subgraph, which is again a graph, exactly like the tool loop.

## Domain types, not chat messages

An agent is an `Agent<I, O>` typed with **rich domain types** (`Trip → PackingList`), not strings or chat-message lists. The model conversation still exists but lives in a side channel (`ExecutionContext.getConversation()`); edges carry business data you can test, serialize, and reason about. The `ToolCallLoop` itself is not special machinery — it is a plain graph built from three ready-made nodes (`nodeSendInput`, `nodeExecuteTool`, `nodeSendToolResult`); a guardrail is just a node inserted after the loop, because the next node sees the complete output of the previous one.

```java
Graph<Trip, Forecast> forecast = ToolCallLoop.builder()
    .inputType(Trip.class, trip -> "Forecast the weather in " + trip.city() + " for " + trip.days() + " days")
    .outputType(Forecast.class)
    .build();
Agent<Trip, Forecast> forecaster = ModelGraphAgent.builder(forecast, chatModel)
    .tools(new WeatherTools())
    .instructions("You are a weather forecaster")
    .build();
```

## ExecutionContext, storage vs attributes

`ExecutionContext` is created per run attempt and forms a **tree**: root for the top-level agent; a subgraph gets a nested context *sharing the parent's conversation* with its own storage; a subagent gets its *own* conversation per a propagation policy (copy of parent's / copy with nothing going back / none); each parallel branch forks (or isolates) its conversation and never merges it back. Contexts carry a path (`forecast/`, `reviews[security]/`) that events use to locate themselves in the tree.

Rule of thumb for the two data channels:

| Channel | Direction | Serialized? | Examples |
|---|---|---|---|
| **Storage** (typed `Key<T>` entries) | produced *by* the run | yes — part of checkpoints, must be JSON-serializable | intermediate `Forecast` |
| **Attributes** | handed *to* the run | no — re-set on resume, may hold live objects | tenant, authenticated caller, trace id |

Nodes *declare* the context they need (plain / `ExecutionContext` / `ModelExecutionContext`); a `GraphAgent` with a node that needs a model refuses to build — the mistake surfaces at build time, not mid-run.

## Composition is exactly three ways

1. **Subgraph** — `AgentNodes.subgraph(name, graph)`: same agent, shares model/tools/instructions/conversation.
2. **Subagent** — `AgentNodes.subAgent(name, agent)`: separate agent, own model/tools/instructions, conversation per propagation policy.
3. **Agent as tool** — `AgentTools.asToolCallback(agent)`: the model decides whether/when to call it with arguments it chooses.

Parallelism is a node like any other: `AgentNodes.parallel(..)` runs branches on their own (virtual, Java 21+) threads with a `SelectionPolicy` (all / first-success-cancel-rest / quorum-with-timeout / custom) and a combiner; a parallel node is **atomic for durability** — an interrupted run re-executes it as a whole. Cycles are bounded by an **iteration budget** (default 100 node executions, subgraphs and subagents included), so a runaway loop ends with an error rather than a bill.

## Cross-cutting concerns via the pipeline

The `ExecutionPipeline` in the context hosts **features** in three roles: **hooks** (run boundaries, may read/modify context), **interceptors** (wrap a node/model/tool call — change args/result, retry, skip), **listeners** (async events for logging/tracing/metrics, cannot disturb the run). The graph knows nothing about any of them; a feature enabled on the top-level agent also observes its subagents.

## Durability: checkpoints give crash recovery *and* human-in-the-loop for free

`CheckpointFeature` installs a node interceptor that saves a **checkpoint** (position, conversation, storage) after each node completes. Re-running the agent with the same run id picks up after the last completed node — finished nodes' model calls and tools are *not* re-executed; it works at any depth, and checkpoints are deleted on completion. The same mechanism powers human-in-the-loop with no extra machinery: `AgentNodes.interrupt(..)` pauses with a question that can wait minutes or days (even across app restarts with a durable store); `agent.resumeResult(runId, approval)` continues.

```java
try {
    agent.result(new Trip("Lisbon", 4));
} catch (InteractionRequiredException ex) {
    PackingList list = agent.resumeResult(ex.getRunId(), new Approval(true, "Looks good")).output();
}
```

**Design consequence to remember:** on resume the graph re-follows its edges from the output of the last completed node, so **edge conditions must be pure functions of that output**. Tool failures don't kill the run either — the exception message is handed back to the model as the tool result so it can recover.

## Java/Kotlin API and integration details

Merged from the two public JVM overview notes on 2026-12-23. Spring AI Agent was announced on 3 December 2026 on top of **Spring AI 2.1**, with a planned merge into **Spring AI 3.0 in May 2027**. The experimental dependency is:

```xml
<dependency>
  <groupId>org.springframework.experimental.ai</groupId>
  <artifactId>spring-ai-agent</artifactId>
  <version>0.8.0</version>
</dependency>
```

Spring AI 2.1 already added session memory with compaction, tool-call confirmation, and reasoning that survives round trips. Spring AI Agent layers type-safe graphs, durability, and A2A interoperability on top. The JetBrains collaboration draws on **Koog** design principles, including type safety and composable graph workflows.

### Agent API and ChatClient interop

`Agent<I, O>` supports synchronous and asynchronous execution; `ChatClientAgent` wraps an existing `ChatClient` as an `Agent<String, O>`:

```java
// Synchronous, wait for the result
AgentRunResult<O> result(I input);
<R> AgentRunResult<O> resumeResult(RunIdentification id, R answer);

// Asynchronous, returns immediately
AgentRun<O> run(I input);
<R> AgentRun<O> resumeRun(RunIdentification id, R answer);
```

```java
Agent<String, String> weatherAgent = ChatClientAgent.builder(weatherClient)
    .name("weather").description("Answers weather questions").build();
ChatClient client = ChatClient.builder(chatModel)
    .defaultTools(AgentTools.asToolCallback(weatherAgent))
    .build();
```

### Streaming with stream-source

The agent API uses **stream-source** for imperative streaming on virtual threads, with a platform-thread fallback on older Java versions. Adapters convert `Source<T>` to and from Reactive Streams; Reactor `Flux`/`Mono` and `WebClient` remain available. The planned Spring AI 3.0 direction is to make the same model available across APIs and remove the mandatory Reactor dependency.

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

### Full graph and orchestration examples

A complete typed graph can combine a tool loop, a guardrail, and a human approval node:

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

For multi-agent orchestration, `GraphAgent` can run subagents in parallel. For example, a triage agent can structure a cancelled-flight message and three rebooking agents can run concurrently:

```java
Node<Disruption, Option> rebook = AgentNodes.parallel("rebook",
    List.of(AgentNodes.subAgent("flights", flights), AgentNodes.subAgent("partners", partners),
        AgentNodes.subAgent("rail", rail)),
    SelectionPolicy.<Option>first().withTimeout(Duration.ofSeconds(30)),
    options -> options.stream().filter(Objects::nonNull).findFirst().orElseThrow(), Option.class);

var graph = Graph.sequence(AgentNodes.subAgent("triage", triage)).then(rebook).build();
var agent = GraphAgent.builder(graph).build();
```

Each subagent can have its own model, tools, instructions, and permissions. Deterministic graph edges choose the next agent; when an agent is used as a tool, the model chooses. `SelectionPolicy` variants include `first()`, `all()`, `firstMatching(..)`, and `atLeast(n, timeout)`. `ExecutionContextPropagation` controls conversation visibility: default `DELEGATED` adds request/answer to the parent conversation, while `FORKED` gives parallel branches a copy and returns only their output.

### Session, checkpoints, and enterprise features

- `SessionFeature` integrates with Spring AI Session for conversation memory and compaction.
- `CheckpointFeature` supports crash recovery and human-in-the-loop resume, with in-memory and file checkpoint stores provided out of the box.
- Subgraphs/subagents and built-in **A2A** protocol support provide enterprise interoperability; an agent can live inside a Spring Boot application and call existing services directly.
- Kotlin has first-class extensions and DSLs such as `start then loop then guardrail` and `transformingEdge(...)`.
- Hooks run at run boundaries, interceptors wrap model calls/tool calls/nodes/conversation updates, and listeners asynchronously observe typed events. Features installed at the top level also apply to subagents.

Watch for expected API churn while the project is incubating, and for Reactor becoming optional across Spring AI as the stream-source direction matures.

## Related
- [[explanation-long-horizon-agents-durable-execution]] — the same checkpoint/resume discipline from the Martin Fowler side
- [[howto-build-effectively-once-agent-workflows]] — idempotency keys and resume across retry layers
- [[explanation-harness-design-coding-agents]] — harness shape as a first-class variable

## References

- [Inside ModelGraphAgent: your agent as a graph (Spring Blog, Eric Bottard, 2026-12-09)](https://spring.io/blog/2026/12/09/spring-ai-modelgraphagent)
- [spring-projects-experimental/spring-ai-agent on GitHub](https://github.com/spring-projects-experimental/spring-ai-agent) — incubating repo; see `DESIGN.md` and offline integration tests (`HumanInTheLoopTests`, `ParallelTests`, `TripPlannerTests`, all run against a scripted model)
- [Spring AI Agent announcement (2026-12-03)](https://spring.io/blog/2026/12/03/spring-ai-agent-announcement)
- [JetBrains blog: Spring AI Agent for Java and Kotlin](https://blog.jetbrains.com/kotlin/2026/12/spring-ai-agent-for-java-and-kotlin-the-next-step-in-the-jetbrains-spring-partnership/) — confirms plan to merge into Spring AI 3.0 (scheduled May 2027)
- [Koog documentation](https://docs.koog.ai/) — JetBrains agentic framework whose design principles overlap with Spring AI Agent
- [A2A protocol](https://a2a-protocol.org/latest/) — interoperability reference for agent-to-agent communication
