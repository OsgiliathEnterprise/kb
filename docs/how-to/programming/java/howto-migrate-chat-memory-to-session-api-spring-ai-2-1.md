---
title: Migrating from ChatMemory to the Session API in Spring AI 2.1
diataxis: How-to Guide
domain: programming
topic: java
source: Spring Blog
source_url: https://spring.io/blog/2026/11/30/spring-ai-chat-memory-to-session-api
date: 2026-11-30
keywords:
- knowledge-base
- java
- programming
- how-to
---
# Migrating from ChatMemory to the Session API in Spring AI 2.1

In Spring AI 2.1 the `ChatMemory` API, its repositories, and `MessageChatMemoryAdvisor` are **deprecated** and will be removed in Spring AI 3.0.0 (the deprecated types keep working until then). The replacement is the **Session API**, which records a conversation as an append-only event log and builds the model's context from a *view* of that log.

## Why the change: message list vs event log

`ChatMemory` stores a plain list of messages per conversation id; `MessageWindowChatMemory` enforces a window by **discarding** the oldest messages — once discarded they are gone, and because the advisor ran outside the tool-calling loop, intermediate tool calls and results were never recorded.

The Session API inverts this: the session is an append-only log of `SessionEvent`s (extensible event types) that is **never modified after an event is appended**. The model receives a *view* of the log; windowing and compaction move the view's start without touching the log. This mirrors event sourcing and durable-execution replay, and matches Anthropic Managed Agents ("the session is not Claude's context window") and OpenHands' append-only event memory.

Consequences:

- The harness (e.g. `ChatClient` with session advisors) keeps **no state between calls** — any application instance can run any turn of a session if calls are serialized.
- Compaction loses nothing: compacted turns stay in the log and remain recallable.
- Tool calls and their results are now part of the history.

## Migration in three steps

**1. Swap the dependency.** Replace the chat-memory repository starter with the session one (auto-configures a `SessionService` on your `DataSource`; PostgreSQL, MySQL, MariaDB, SQL Server, H2 supported):

```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-model-session-jdbc</artifactId>
</dependency>
```

For non-embedded databases set `spring.ai.session.repository.jdbc.initialize-schema=always` in development, or apply the schema with your migration tool.

**2. Swap the advisors.**

```java
// Before
ChatMemory chatMemory = MessageWindowChatMemory.builder().maxMessages(20).build();
ChatClient chatClient = ChatClient.builder(chatModel)
    .defaultAdvisors(MessageChatMemoryAdvisor.builder(chatMemory).build())
    .build();

// After
ChatClient chatClient = ChatClient.builder(chatModel)
    .defaultAdvisors(SessionAdvisors.builder(sessionService).build())
    .build();
```

`SessionAdvisors` builds two advisors: a **turn advisor** that runs once per `ChatClient` call, around the tool-calling loop (finds or creates the session), and a **memory advisor** that runs inside the loop once per round (loads the active view, builds the prompt, stores user messages / tool results / replies).

**3. Pass the session id with every call.**

```java
String answer = chatClient.prompt()
    .user("What did we decide about the invoice?")
    .advisors(SessionAdvisors.session(sessionId))
    .call()
    .content();
```

The context key is the same as `ChatMemory.CONVERSATION_ID`, so existing parameter-based calls work unchanged. There is deliberately **no default session**: a request without an id fails with `IllegalStateException`, because a shared default would silently merge different users' histories.

## API mapping

| Chat memory | Session memory |
| --- | --- |
| `MessageChatMemoryAdvisor.builder(chatMemory)` | `SessionAdvisors.builder(sessionService)` |
| `ChatMemory.CONVERSATION_ID` | same key, or `SessionAdvisors.session(id)` |
| `MessageWindowChatMemory`, `maxMessages(20)` | `EventFilter.lastN(20)` on the memory advisor, or a compaction |
| `chatMemory.get/add/clear(id)` | `sessionService.getActiveMessages / appendMessage / delete(id)` |
| `ChatMemoryRepository`, `InMemoryChatMemoryRepository` | `SessionRepository`, `InMemorySessionRepository` |
| `JdbcChatMemoryRepository` + starter | `JdbcSessionRepository` + `spring-ai-starter-model-session-jdbc` |
| Cassandra, Neo4j, MongoDB, Redis repositories | no counterpart yet (planned before 3.0.0; first in Spring AI Session Extensions) |

The direct counterpart of a window:

```java
SessionAdvisors.builder(sessionService)
    .memory(memory -> memory.eventFilter(EventFilter.lastN(20)))
    .build();
```

Note: `VectorStoreChatMemoryAdvisor` is **not** deprecated — it is not built on `ChatMemory` (it stores messages in a `VectorStore` and retrieves by similarity), and sessions have no semantic-recall counterpart yet.

## Context compaction

Compaction = a **trigger** (when) + a **strategy** (what stays in the view):

```java
SessionAdvisors.builder(sessionService)
    .compaction(new TurnCountTrigger(20),
        WindowCompactionStrategy.builder()
            .lastTurns(10)
            .summarizer(ChatModelSummarizer.builder(chatModel).build())
            .build())
    .build();
```

Available in 2.1: `TurnCountTrigger`, `TokenCountTrigger`, `CompositeCompactionTrigger.anyOf(...)`; `WindowCompactionStrategy` (last events / last turns / token budget); optional `ChatModelSummarizer`.

Rules to know:

- Every compaction keeps the newest turn and starts the retained window at a **turn boundary**, so a view never contains a tool result without its call.
- Compaction runs after a turn completes, best effort (failures are logged, the reply is still returned); `asyncCompaction(true)` defers it until after the reply.
- Each compaction is itself an event recording where the view starts from then on.
- With a summarizer, removed events are condensed into a **rolling summary turn** placed at the front of the view (stored as two synthetic user/assistant events to preserve alternation). The summarization call bypasses the advisor chain and can use a different model; if it fails, the view is unchanged — no history is lost.

## Recalling compacted history

Events outside the view stay retrievable: `SessionService.searchEvents` does keyword search over the whole session log, and `SessionRecallTools` exposes it to the model as the `conversation_search` tool:

```java
ChatClient chatClient = ChatClient.builder(chatModel)
    .defaultAdvisors(SessionAdvisors.builder(sessionService)
        .sessionIdInToolContext(true)
        .build())
    .defaultTools(SessionRecallTools.builder(sessionService).build())
    .build();
```

`sessionIdInToolContext(true)` is off by default because it lets every tool of the call read the id. The search is keyword-based, single-session, does not cover tool results, and is not semantic.

## Behaviour changes to check before switching

- **Existing conversations are not migrated** — no shared tables, no conversion tool. Copy them yourself:

  ```java
  sessionService.findOrCreate(CreateSessionRequest.builder().id(conversationId).build());
  chatMemory.get(conversationId).stream()
      .filter(message -> !(message instanceof SystemMessage))
      .forEach(message -> sessionService.appendMessage(conversationId, message));
  ```

- **Tool calls are now stored** (memory advisor runs inside the tool loop), so advisors ordered around it may see different messages than before.
- **System messages are not stored** — treat them as configuration and supply them per request via `defaultSystem(...)` / `.system(...)`.
- **Sessions expire**: default TTL 60 days (`spring.ai.session.time-to-live`); expired sessions are not auto-removed — schedule `sessionService.deleteExpiredSessions(Instant.now())`.
- **One call per session at a time** — serialize calls on the same session in the application.

## If you came from the community project

The Spring AI Session community project (last release 0.10.0, repo archived 2026-12-01) moved into Spring AI: Maven coordinates change from `org.springaicommunity:spring-ai-session` to `org.springframework.ai:spring-ai-session`, advisors move to `spring-ai-session-advisor` (keep only one on the classpath). User id became session metadata (`SessionAttributes.PRINCIPAL_NAME`), the four compaction strategies collapsed into `WindowCompactionStrategy`, and the JDBC schema is new with no conversion script. Branch isolation for sub-agents was dropped — use a separate session per sub-agent instead (Spring AI Agent Utils 0.15 gives each sub-agent run a child session naming its caller).

## Beyond conversation memory

The event types are extensible: applications can append their own events (never sent to the model), making the log a general agent-harness state store — e.g. Spring AI Session Extensions records `TURN.STATUS` / `TURN.QUESTION` / `TURN.ANSWER` / `TURN.INTERRUPT` so a tool call waiting for human confirmation survives a restart, and Agent Utils implements cross-session recall on top of session search.

## References

- [From ChatMemory to the Session API in Spring AI 2.1 (Christian Tzolov, Spring Blog)](https://spring.io/blog/2026/11/30/spring-ai-chat-memory-to-session-api)
- [Session Memory reference documentation](https://docs.spring.io/spring-ai/reference/2.1-SNAPSHOT/memory/session/index.html)
- [Migrating to Session Memory (upgrade guide)](https://docs.spring.io/spring-ai/reference/2.1-SNAPSHOT/upgrading/session-memory.html)
- [spring-ai-chat-memory-to-session-demo](https://github.com/tzolov/spring-ai-chat-memory-to-session-demo)
- Related in KB: [Spring AI 2.1.0 GA overview](../../../explanations/programming/java/explanation-spring-ai-2-1-mcp-modern-decision-models-session-api.md), [Human-in-the-loop tool call confirmation (park/resume)](howto-spring-ai-tool-call-confirmation-park-resume.md)
