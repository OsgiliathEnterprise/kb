---
title: 'Fault-Tolerant MCP Servers with Temporal: Durable Execution for Long-Running
  Agent Tools'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: DZone AI/ML
source_url: https://dzone.com/articles/fault-tolerant-mcp-servers-temporal
date: 2026-12-03
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Fault-Tolerant MCP Servers with Temporal: Durable Execution for Long-Running Agent Tools

AI agents increasingly invoke tools whose real work takes minutes — document generation, code analysis, data sync, infrastructure automation. Treating such an MCP tool call as an ordinary request-response handler creates a **fragile coupling between the lifetime of the MCP connection and the lifetime of the underlying operation**: a client restart, HTTP disconnect, worker crash, or redeployment kills in-flight work.

The pattern (demonstrated with Temporal Java SDK 1.40.0 + MCP Java SDK 2.2.0, which supports the stateless MCP `2026-07-28` spec): the MCP server accepts the tool request, **starts a durable Workflow, returns a stable execution identifier**, and later requests retrieve the result. The operation then survives client restarts, disconnects, worker crashes, transient dependency failures, and redeployments without re-running completed steps — Temporal reconstructs workflow progress from persisted Event History when execution moves between workers.

## Start: derive the Workflow ID from business identity

```java
String workflowId = "agent-job-" + request.executionKey();

WorkflowOptions options = WorkflowOptions.newBuilder()
    .setWorkflowId(workflowId)
    .setTaskQueue("agent-execution")
    .build();

AgentWorkflow workflow =
    workflowClient.newWorkflowStub(AgentWorkflow.class, options);

WorkflowClient.start(workflow::run, request);

return new StartResult(workflowId, "RUNNING");
```

- A Task Queue is required when creating a Workflow stub.
- Deriving the ID from a stable request key (not from the socket/HTTP request) moves **deduplication into the orchestration boundary**: retries at proxies, clients, agent frameworks, or app layers reuse the intended execution instead of starting several independent ones with duplicated side effects.

## Durable progress belongs inside the Workflow; external calls belong in Activities

Workflow code is replayed from history, so nondeterministic side effects (HTTP requests, DB mutations, LLM calls) must not execute directly in workflow logic:

```java
public AgentResult run(AgentRequest request) {
    Plan plan = activities.createPlan(request);
    ToolResult toolResult = activities.executeTool(plan);
    return activities.storeResult(request.executionKey(), toolResult);
}
```

Make failure behavior explicit on Activities rather than inheriting MCP request-timeout assumptions:

```java
ActivityOptions options = ActivityOptions.newBuilder()
    .setStartToCloseTimeout(Duration.ofMinutes(2))
    .setRetryOptions(RetryOptions.newBuilder()
        .setInitialInterval(Duration.ofSeconds(1))
        .setBackoffCoefficient(2.0)
        .setMaximumInterval(Duration.ofSeconds(30))
        .setMaximumAttempts(8))
    .build();
```

Start-to-close is strongly recommended to detect worker loss or stalled attempts; retry backoff stays durable even when the worker process disappears, because retry state lives in the Temporal Service.

## Retries are at-least-once: build idempotency keys

A completed Activity is observed as completed once by the Workflow, but an Activity may **execute more than once** before completion is recorded (first call succeeds, worker crashes before reporting). The stable key across retries is Workflow Run ID + Activity ID:

```java
String idempotencyKey =
    Activity.getExecutionContext().getInfo().getWorkflowRunId()
    + ":"
    + Activity.getExecutionContext().getInfo().getActivityId();

return remoteExecutor.execute(command, idempotencyKey);
```

The receiving system should persist that key and return the original outcome on redelivery. Durable orchestration without idempotent side effects preserves workflow progress while still duplicating external mutations.

## Disconnect ≠ cancellation (three different operations)

Under modern MCP Streamable HTTP, cancellation is represented by **closing the in-flight request stream** (earlier revisions used `notifications/cancelled`). A caller timing out does not prove server-side work has stopped. Consequences for durable agent execution:

1. **An MCP disconnect should only mean "the client stopped waiting"** — it must not automatically cancel the Workflow, or a Wi-Fi blip / proxy timeout becomes a business cancellation signal.
2. **Cancellation is an explicit tool**, e.g. `cancel_agent_job`, targeting the workflow by ID:

```java
WorkflowStub workflow =
    workflowClient.newUntypedWorkflowStub(workflowId);

workflow.cancel();
```

   Temporal cancellation is cooperative — workflows can observe it and clean up; long-running Activities need **heartbeats** so cancellation can be delivered and progress checkpointed (an Activity without heartbeats may run until timeout after cancellation).
3. **Result retrieval is independent of the original connection**: a later `get_agent_job` call reconstructs a stub from the Workflow ID and waits for or inspects the durable execution.

## Authorization: workflow IDs are not bearer credentials

A stored execution record should bind the Workflow ID to the authenticated tenant/account/principal, and every retrieval or cancellation request must validate that relationship before contacting Temporal. Legacy MCP session deployments need an extra precaution: session identifiers alone do **not** provide user isolation (per the Java SDK docs).

## Fault-test at the boundaries durability is supposed to survive

- Terminate a worker after an Activity completes → another worker reconstructs state from Event History and continues without re-running completed steps.
- Dependency returns transient failures until the Retry Policy succeeds.
- Close the MCP connection immediately after Workflow start, then retrieve the result through a **fresh client process** using the same Workflow ID.
- Test worker shutdown under realistic Activity load: abrupt termination can cause running attempts to time out and retry.

## Ecosystem context

This is now a recognized pattern beyond one blog post: the Python [mcp-agent SDK](https://docs.mcp-agent.com/mcp-agent-sdk/advanced/durable-agents) ships Temporal as an execution engine for durable agent workflows (including nested MCP server calls and elicitation), and its [Temporal integration docs](https://docs.mcp-agent.com/advanced/temporal) advertise automatic retries, pause/resume, and time-travel debugging. The general recovery vocabulary (restart vs resume, state-based vs log-based runtimes) is covered in the [Durable Executions topic](../../systemdesign/durableexecutions/explanation-timeout-attempt-state-model-for-paid-upstream-calls.md).

The article's own caveat: snippets are documentation-aligned illustrative code, not executed as part of the write-up.

![Durable MCP execution pattern](explanation-fault-tolerant-mcp-servers-temporal-durable-execution.svg)

## References

- [Building Fault-Tolerant MCP Servers With Temporal for Durable AI Agent Execution (DZone)](https://dzone.com/articles/fault-tolerant-mcp-servers-temporal)
- [mcp-agent SDK: Durable Agents with Temporal](https://docs.mcp-agent.com/mcp-agent-sdk/advanced/durable-agents)
- [mcp-agent SDK: Temporal Integration](https://docs.mcp-agent.com/advanced/temporal)
