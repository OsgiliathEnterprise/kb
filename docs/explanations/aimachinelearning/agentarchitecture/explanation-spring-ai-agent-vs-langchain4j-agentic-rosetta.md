---
title: 'Spring AI Agent vs LangChain4j Agentic: One Workflow, Two Programming Models'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: DZone AI/ML
source_url: https://dzone.com/articles/spring-ai-agent-langchain4j-part1
date: 2026-12-29
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Spring AI Agent vs LangChain4j Agentic: One Workflow, Two Programming Models

A useful way to compare agent frameworks is to hold the **application contract and conformance tests constant** and change only the agent library. The `java-ai-agentic-rosetta` project does exactly that: two Spring Boot 4.2 modules implement the same reviewed-product-note workflow, expose the same REST API, and run the same tests against the same local Ollama model.

## The shared workflow

1. A writer agent drafts a note of at most 80 words and must call `productSpec` to obtain a specification token.
2. A reviewer returns structured output (`Review(score, feedback)`).
3. A deterministic policy accepts a grounded draft with score at least 7, or stops at the maximum of 2 iterations.
4. The run pauses with status `AWAITING_APPROVAL` and resumes through a second HTTP request containing the human decision.

The API uses `POST /api/v1/reports` and `POST /api/v1/reports/{runId}/approval`. Errors follow RFC 9457 Problem Details: 400 for invalid input, 404 for an unknown run, and 409 for an already-decided run.

![Two agent libraries implementing the same suspended workflow](spring-ai-langchain4j-workflow.svg)

## Programming-model differences

| Aspect | Spring AI Agent 0.8.0 | LangChain4j agentic 1.24.1-beta34 |
| --- | --- | --- |
| Core abstraction | Typed graph of nodes and edges | Annotated Java interfaces and agent services |
| Loop control | Conditional graph edges | `@SequenceAgent`, `@LoopAgent`, and exit conditions |
| Human pause | Interrupt node plus checkpoints | Suspended response plus agentic scope |
| Tools | Graph/agent tool calling; the example also exposes tools to the reviewer | Tools scoped to each declarative agent |
| Runtime reach | Spring AI / Spring Boot focus | Also supports Quarkus, Micronaut, Helidon, and vanilla Java |

The important distinction is not merely syntax. Spring AI Agent makes control flow explicit as graph structure; LangChain4j agentic lets annotated interfaces declare the workflow and the library construct it at runtime.

## Durability and integration findings

The companion repository README documents several non-obvious differences:

- Spring AI Agent uses `CheckpointFeature` with in-memory or file checkpoint stores. LangChain4j agentic keeps the agentic scope in its registry in the example; persistence beyond one instance requires an application-provided `AgenticScopeStore` through `AgenticScopePersister.setStore` before the first workflow call.
- The Spring AI module keeps an application run registry to distinguish unknown runs from completed runs and to retain the latest draft. LangChain4j retains completed scopes, which makes that distinction simpler in this example.
- LangChain4j's human-approval step runs again on resume and returns the stored answer when present. Its `SuspendedResponse` type is in an internal package, so treat that detail as version-sensitive.
- Spring AI Agent's reviewer can execute tool calls before reading structured output; the application resets the conversation at each node so writer and reviewer prompts remain separate.
- Testcontainers integration differs: the Spring AI starter provides connection details through `@ServiceConnection`, while the LangChain4j example uses `@DynamicPropertySource`.

Both implementations passed the shared conformance suite in the repository's reported builds. That is evidence of contract compatibility, not proof that the libraries are equivalent in every failure mode or deployment topology.

## Operational cautions

- Spring AI Agent is incubating; expect API churn. Pin the exact versions rather than copying an unpinned dependency.
- A single-instance LangChain4j registry is not durable workflow storage. Design checkpoint/scope persistence before adding replicas or restarts.
- Keep the review policy deterministic. A model-generated score must not be the only authority for a consequential decision.
- The article is Part 1 and emphasizes the shared contract; the repository README contains additional implementation findings and measured build timings.

## Part 2: resume without another model call

The Part 2 walkthrough focuses on the suspended reviewer loop. When the run resumes, restored `Note` state and configuration are used to reevaluate review edges; the workflow returns to the approval node and consumes the stored human decision. The resumed request **calls the model zero times**.

This matters for conformance and cost tests: resume should be a deterministic state transition, not an implicit regeneration of the note or reviewer response. Preserve the run ID, checkpoint contents, and prior decision so duplicate or repeated approval requests cannot create a new model call.

## Related

- [[explanation-spring-ai-agent-modelgraphagent-typed-graph]] — deeper Spring AI Agent graph, checkpoint, streaming, and A2A concepts.
- [[howto-build-effectively-once-agent-workflows]] — idempotency and resume across retry layers.

## References

- [DZone: Agentic Workflows in Java — Spring AI Agent vs LangChain4j, Part 1](https://dzone.com/articles/spring-ai-agent-langchain4j-part1)
- [DZone: Spring AI Agent vs LangChain4j, Part 2 — resume behavior](https://dzone.com/articles/spring-ai-agent-langchain4j-part2)
- [java-ai-agentic-rosetta repository and conformance-suite README](https://github.com/nicolasduminil/java-ai-agentic-rosetta)
- [RSS feed item used for discovery, Part 1](https://feeds.dzone.com/link/23558/17578497/spring-ai-agent-langchain4j-part1)
- [RSS feed item used for discovery, Part 2](https://feeds.dzone.com/link/23558/17578831/spring-ai-agent-langchain4j-part2)
