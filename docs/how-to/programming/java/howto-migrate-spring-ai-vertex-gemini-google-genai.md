---
title: How to Migrate Spring AI from the Vertex AI Gemini Module to the Google GenAI
  SDK
diataxis: How-to Guide
domain: programming
topic: java
source: DZone AI/ML
source_url: https://dzone.com/articles/spring-ai-google-genai-migration
date: 2026-12-04
keywords:
- knowledge-base
- java
- programming
- how-to
---
# How to Migrate Spring AI from the Vertex AI Gemini Module to the Google GenAI SDK

## Goal and background

Migrate a Spring Boot application off the deprecated `spring-ai-starter-model-vertex-ai-gemini` module onto the new **Google GenAI** integration. This is now mandatory:

- Google deprecated the generative-AI part of the Vertex AI SDK in favor of the **Google Gen AI SDK**; recent releases print deprecation warnings and the functions are being removed from SDK versions during 2026. At Cloud Next 2026 the Vertex AI product was folded into the Gemini Enterprise Agent Platform.
- **Spring AI 2.0** (GA June 2026) consolidated its Google providers around the Gen AI SDK and targets **Spring Boot 4.0/4.1 with Jackson 3**.

The migration is mechanical but touches five things that fail at different times — two of them **silently**:

| What changes | When you notice |
| --- | --- |
| The artifact id | Build time (warning or resolution failure) |
| Package and class names | Compile time |
| Property keys | Startup — or silently as defaults |
| Authentication mode | First call, as a permission error |
| Tool calling behavior | Runtime, in an untested flow |

Plan the Spring Boot 4.x upgrade and the Spring AI upgrade **as one piece of work**.

## Step 1: Swap the dependency

Replace:

```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-model-vertex-ai-gemini</artifactId>
</dependency>
```

with:

```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-model-google-genai</artifactId>
</dependency>
```

Artifact names on the Google side have shifted more than once — **search your build files for `vertex`** rather than trusting one name (older projects may carry `spring-ai-vertex-ai-gemini-spring-boot-starter` or the manual-config dependency `spring-ai-vertex-ai-gemini`).

## Step 2: Update imports and class names

The package moved to `org.springframework.ai.google.genai`; the underlying client is `com.google.genai.Client` instead of `com.google.cloud.vertexai.VertexAI`. In a typical Spring Boot service you will mostly **delete** code, because the starter auto-configures the model:

```java
@RestController
class AnswerController {
    private final ChatClient chatClient;

    AnswerController(ChatClient.Builder builder) {
        this.chatClient = builder.build();
    }

    @GetMapping("/answer")
    String answer(@RequestParam String question) {
        return chatClient.prompt(question).call().content();
    }
}
```

If you build models manually, the embedding equivalents are `GoogleGenAiEmbeddingConnectionDetails` (replaces `VertexAiEmbeddingConnectionDetails`) and `GoogleGenAiTextEmbeddingModel`.

## Step 3: Rename every property (the silent-failure step)

Unrecognized properties are **ignored, not rejected** — the app starts with defaults and behaves differently. Two changes at once: the prefix moves from `spring.ai.vertex.ai.gemini` to `spring.ai.google.genai`, and Spring AI 2.0 removed the `.options` segment project-wide.

| Old key | New key |
| --- | --- |
| `spring.ai.model.chat=vertexai` | `spring.ai.model.chat=google-genai` |
| `spring.ai.vertex.ai.gemini.project-id` | `spring.ai.google.genai.project-id` |
| `spring.ai.vertex.ai.gemini.location` | `spring.ai.google.genai.location` |
| `spring.ai.vertex.ai.gemini.credentials-uri` | `spring.ai.google.genai.credentials-uri` |
| `spring.ai.vertex.ai.gemini.chat.options.model` | `spring.ai.google.genai.chat.model` |
| `spring.ai.vertex.ai.gemini.chat.options.temperature` | `spring.ai.google.genai.chat.temperature` |
| `spring.ai.vertex.ai.gemini.chat.options.top-k` | `spring.ai.google.genai.chat.top-k` |
| `spring.ai.vertex.ai.gemini.chat.options.max-output-tokens` | `spring.ai.google.genai.chat.max-output-tokens` |

Working configuration after migration:

```properties
spring.ai.google.genai.project-id=my-project
spring.ai.google.genai.location=us-central1
spring.ai.google.genai.chat.model=gemini-2.5-flash
spring.ai.google.genai.chat.temperature=0.5
```

**Model default trap:** the old module defaulted to `gemini-2.0-flash`, the new one to `gemini-2.5-flash`. If you never set the model explicitly, your application changes model on upgrade without telling you — set it explicitly so the choice lives in the repository.

## Step 4: Pick the authentication mode deliberately

One property decides which backend the client uses:

- **`api-key` set** → calls the Gemini Developer API with that key.
- **`api-key` unset + `project-id`/`location`** → calls Vertex AI using Google Cloud credentials (the workload's own service account).

The API key **wins if both are present**. A team that sets both during testing will find its service account permissions silently ignored — the symptom is a permission error mentioning the wrong project, or quota charged to the wrong account. For services running on Google Cloud, use Vertex mode:

```properties
# Vertex AI mode, using the workload's own credentials
spring.ai.google.genai.project-id=my-project
spring.ai.google.genai.location=us-central1
```

Make sure no `GOOGLE_API_KEY` or `spring.ai.google.genai.api-key` is set anywhere in the environment — check container images, deployment manifests, and mounted `.env` files.

## Step 5: Migrate embeddings too

Teams remember the chat model and forget the embeddings; those break at the next vector store write. Swap the embedding starter to `spring-ai-starter-model-google-genai-embedding`; the old `spring.ai.vertex.ai.embedding` prefix becomes `spring.ai.google.genai.embedding`:

```properties
spring.ai.model.embedding.text=google-genai
spring.ai.google.genai.embedding.project-id=my-project
spring.ai.google.genai.embedding.location=us-central1
spring.ai.google.genai.embedding.text.model=text-embedding-004
spring.ai.google.genai.embedding.text.task-type=RETRIEVAL_DOCUMENT
```

**Warning:** if the embedding model or dimensionality changes during migration, every vector already in your store becomes meaningless (different space). Keep the model identical or plan a **full reindex** — do not discover this from a search that quietly returns irrelevant documents.

## Step 6: Check tool calling separately

Spring AI 2.0 moved tool calling out of individual chat models into the advisor chain: a `ToolCallingAdvisor` is now registered automatically and runs the loop each model used to run itself. Usually invisible — but if your old configuration used `internal-tool-execution-enabled` or `proxy-tool-calls` to control who executes tools, that behavior now lives elsewhere. Review any code that deliberately intercepted tool calls, and treat tool calling as a separate verification item.

## Step 7: Verify before deploying

Three checks are enough:

1. **Which model answered** — response metadata carries it:

   ```java
   ChatResponse response = chatClient.prompt("hello").call().chatResponse();
   System.out.println(response.getMetadata().getModel());
   System.out.println(response.getMetadata().getUsage().getTotalTokens());
   ```

2. **Which identity made the call** — check Google Cloud audit logs for the request; the principal should be your service account, not a key.
3. **No property silently dropped** — start once in staging with the failure switch on so unknown keys are reported instead of ignored:

   ```shell
   java -jar app.jar --spring.config.ignore-unknown-properties=false
   ```

   This is the fastest way to find a leftover `spring.ai.vertex.ai.gemini.*` key hiding in a profile file.

## References

- [Spring AI Migration: From the Vertex AI Gemini Module to the Google GenAI SDK (DZone, Dec 2026)](https://dzone.com/articles/spring-ai-google-genai-migration)
- [Google GenAI Chat — Spring AI Reference](https://docs.spring.io/spring-ai/reference/api/chat/google-genai-chat.html)
- [Google GenAI Text Embeddings — Spring AI Reference](https://docs.spring.io/spring-ai/reference/api/embeddings/google-genai-embeddings-text.html)
- [Spring AI 2.0.0 GA announcement (Spring Blog)](https://spring.io/blog/2026/06/12/spring-ai-2-0-0-GA-available-now/)
