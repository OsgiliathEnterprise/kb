---
title: 'Spring AI Agent: ModelGraphAgent as a Typed Graph Harness Around a Model'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: Spring Blog
source_url: https://spring.io/blog/2026/12/09/spring-ai-modelgraphagent
date: 2026-12-09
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

![Diagram 1 — explanation-spring-ai-agent-modelgraphagent-typed-graph](explanation-spring-ai-agent-modelgraphagent-typed-graph-excalidraw-1.svg)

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

## Related
- [[explanation-long-horizon-agents-durable-execution]] — the same checkpoint/resume discipline from the Martin Fowler side
- [[howto-build-effectively-once-agent-workflows]] — idempotency keys and resume across retry layers
- [[explanation-harness-design-coding-agents]] — harness shape as a first-class variable

## References

- [Inside ModelGraphAgent: your agent as a graph (Spring Blog, Eric Bottard, 2026-12-09)](https://spring.io/blog/2026/12/09/spring-ai-modelgraphagent)
- [spring-projects-experimental/spring-ai-agent on GitHub](https://github.com/spring-projects-experimental/spring-ai-agent) — incubating repo; see `DESIGN.md` and offline integration tests (`HumanInTheLoopTests`, `ParallelTests`, `TripPlannerTests`, all run against a scripted model)
- [Spring AI Agent announcement (2026-12-03)](https://spring.io/blog/2026/12/03/spring-ai-agent-announcement)
- [JetBrains blog: Spring AI Agent for Java and Kotlin](https://blog.jetbrains.com/kotlin/2026/12/spring-ai-agent-for-java-and-kotlin-the-next-step-in-the-jetbrains-spring-partnership/) — confirms plan to merge into Spring AI 3.0 (scheduled May 2027)
