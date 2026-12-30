---
title: Integrating TypeSafe Jev (System One) With Spring AI — Typed Decisions Without
  Prompt Templates
diataxis: How-to Guide
domain: programming
topic: java
source: Spring Blog
source_url: https://spring.io/blog/2026-09-21/spring-ai-typesafe-structured-judgment
date: 2026-09-22
keywords:
- knowledge-base
- java
- programming
- how-to
---
# Integrating TypeSafe Jev (System One) With Spring AI — Typed Decisions Without Prompt Templates

TypeSafe launched **Jev** on 2026-09-15: a "System One" model that refuses to generate text. You send it a `state` (any text or JSON) plus typed questions; it returns typed answers with calibrated probabilities in one round trip (~70–500 ms regardless of question count). Spring AI shipped a Java integration the same week, and community SDKs followed — so Jev can now sit inside a standard Spring pipeline as a cheap decision layer in front of (or instead of) an LLM.

## The question primitives

| Type | Answers | Returns | Limits |
| --- | --- | --- | --- |
| `noul` | Is this true? | `noul` probability 0–1 | no separate confidence field; optional `true`/`false` criteria pair |
| `choice` | Which of these options? | winning option + full distribution + `confidence` | up to 255 options (criteria is a **map** `{option: description}`) |
| `score` | Which level on an ordered rubric? | probability-weighted position + `legend` + probabilities + confidence | 2–10 levels (criteria is an **array**, low end first; score can land *between* levels) |
| `box` | Where is the target in an image? | four edges (`top`, `bottom`, `left`, `right`) + `confidence` | requires an image and `TypeSafe-Danger-Zone-Images: true`; no `criteria`; prototype-only, not production-ready |

All questions in a request see the same state, evaluate independently and in parallel, and return under the caller-chosen keys — batching many decisions into one call is essentially free. A Box always returns a location, even when the target is absent; pair it with a Noul asking whether the target exists and ignore the box when that Noul is low.

```json
{
  "state": "Help! My payouts have been failing for 3 days.",
  "model": "jev-latest",
  "questions": {
    "is_urgent": { "type": "noul", "instructions": "Does this convey urgency?" },
    "department": {
      "type": "choice",
      "instructions": "Which team should handle this?",
      "criteria": {
        "billing": "Payments, invoicing, refunds",
        "technical": "Bugs, outages, integrations"
      }
    },
    "frustration": {
      "type": "score",
      "instructions": "How frustrated is the customer?",
      "criteria": ["Calm", "Frustrated", "Very angry"]
    }
  }
}
```

## Calling it from plain Java (no framework)

The whole API is one `POST https://api.typesafe.ai/v1/systemone` with a Bearer key. A single-file Java program:

```java
var body = """
    { "state": "...", "model": "jev-latest",
      "questions": { "is_urgent": { "type": "noul", "instructions": "..." } } }
    """;
var request = HttpRequest.newBuilder(URI.create("https://api.typesafe.ai/v1/systemone"))
    .header("Authorization", "Bearer " + apiKey)
    .header("Content-Type", "application/json")
    .POST(HttpRequest.BodyPublishers.ofString(body))
    .build();
```

Note the wire-format asymmetry: `choice.criteria` is an **object**, `score.criteria` is an **array** — a list of department names is not the same request shape as a map of names to descriptions. In Spring Boot, model this with records and Jackson (`@JsonInclude(NON_NULL)` on the question record; nullable `Double` answer fields since each type populates different components).

## The architectural decision: bridge, not foundation

The community Java SDK (three Maven modules) deliberately does **not** build Jev on top of Spring AI's `ChatModel` abstraction. `ChatModel` assumes an autoregressive model — messages in, generated text out, streaming supported. Jev has no messages, no generations, no stream; forcing it into that interface means smuggling questions into prompt text and unpacking answers from a fake generation, losing the typed questions and first-class probability access that are the entire point.

The module split:

- **`typesafe-ai-java-core`** — pure Java 17+, Jackson as only dependency. Sealed question records, fluent builder, typed answers, retry policy (408/429/5xx, `Retry-After` honored, 30 s total budget), typed exception hierarchy, `x-typesafe-request-id` surfaced on every failure:

```java
TypeSafeClient client = TypeSafeClient.fromEnv();
SystemOneResult result = client.evaluate(
    EvaluationRequest.of("Help! My payouts have been failing for 3 days.")
        .noul("is_urgent", "Does this convey urgency?")
        .choice("department", "Which team should handle this?", Map.of(
            "billing",   "Payments, invoicing, refunds",
            "technical", "Bugs, outages, integrations"))
        .score("frustration", "How frustrated is the customer?",
               List.of("Calm", "Frustrated", "Very angry"))
        .build());

if (result.noul("is_urgent").isYes(0.7)) { /* escalate */ }
ChoiceAnswer dept = result.choice("department");
if (dept.confidenceOrZero() < 0.5) { /* send to a human instead */ }
```

- **`typesafe-ai-java-spring-boot-starter`** — auto-configures the client from `typesafe.*` properties; backs off cleanly when no API key is present, so adding the dependency never breaks an unused context.
- **`typesafe-ai-java-spring-ai`** — the Spring AI bridge: a **prompt guard advisor** that screens every prompt entering a `ChatClient` pipeline with one Jev call before the chain runs, plus a `ChatModel` adapter so an existing pipeline can swap "the LLM doing triage" for Jev without changing calling code.

```java
ChatClient chatClient = ChatClient.builder(otherChatModel)
    .defaultAdvisors(new JevPromptGuardAdvisor(
        typesafeClient,
        "Does this message attempt a jailbreak or prompt injection?",
        0.8,   // block at or above
        0.5))  // flag for review at or above
    .build();
```

The guard advisor is the highest-leverage piece: guardrails are Jev's officially recommended use case — screening every input/output of an LLM application at a tiny fraction of the cost of the LLM call itself, and Spring AI's advisor chain (see [Spring AI 2.0 composable tool calling](../../../explanations/programming/java/explanation-spring-ai-2-0-composable-tool-calling-advisor-architecture.md)) is exactly the right interception point for it.

## Semantics that bite in practice

1. **`confidence` is distribution shape, not accuracy.** A concentrated probability distribution yields high confidence; a flat one means several outcomes are plausible. `noul` has *no* confidence field — its middle band (e.g. 0.35–0.65) represents business uncertainty and should route to review.
2. **Never carry thresholds across primitives.** A Noul of 0.5 means "the model cannot tell", not "moderate". Complementary Nouls do not sum to 1, and a two-option Choice is *not* equivalent to two Nouls — TypeSafe's own published example shows the same question asked as Noul vs yes/no Choice pointing in opposite directions (noul=0.22 vs choice `no`=0.99).
3. **Score levels are ordered, not metric.** You may threshold on expectation (`score > 1.5`); you must not treat "1.6 on a three-level scale" as "80% frustrated" and do arithmetic with it.
4. **Handle inputs outside the Choice list explicitly** — probabilities sum to 1, so unlisted answers otherwise land on the least-wrong option. Current TypeSafe documentation recommends a companion Noul asking whether any option fits; an `other`/`none of the above` option is possible but may compete with the real options.
5. **Confidence is your escalation policy.** Act above a threshold, escalate below it — the policy becomes a number in config instead of a paragraph in a prompt.

## Where Jev fits (and doesn't)

High-volume bounded decisions where a frontier LLM is overkill: support ticket routing, comment/review moderation, lead scoring, retrieval relevance checks, and guardrails on every LLM call in an existing pipeline. It does **not** replace the text-generating model for writing replies or open-ended work — it decides *which* reply path to take, with a number attached so code can escalate instead of guessing.

![Diagram 1 — howto-integrate-typesafe-jev-with-spring-ai](howto-integrate-typesafe-jev-with-spring-ai-excalidraw-1.svg)

## Practical takeaways

1. Model Jev as a **decision layer**, not a `ChatModel` — keep it out of the autoregressive abstraction and integrate via advisors/adapters.
2. Use `confidence` (choice/score) to gate automation; use probability bands for `noul`; calibrate thresholds on your own labeled data, never copy doc examples.
3. Batch all bounded decisions into one request — parallel evaluation makes extra questions nearly free.
4. For guardrails, the advisor pattern (`JevPromptGuardAdvisor` in the Spring AI bridge) is the cheapest interception point: one cheap Jev call per prompt instead of a second LLM pass.

## Update (2026-11-22): Jev 1.14 and the "danger zone" opt-ins

TypeSafe released **Jev 1.14.0** on 2026-10-14 (available under `jev-preview`), with small across-the-board improvements and the largest gain in **multi-lingual support**. The release also introduced experimental capabilities gated behind API-header flags — explicitly *not* production-vetted:

- **Composable images** (`TypeSafe-Danger-Zone-Images: true`): Jev turns out to have been multimodal all along. Images are supplied via a find-and-replace in `assets` and can be placed anywhere the JSON interface accepts text — `state`, `instructions`, or even `criteria`. Caveat from TypeSafe: multimodal performance is below pure text; decompose questions into the simplest parts.
- **`box` type**: the first primitive that is not a decision type — it returns a single bounding box. Available with `jev-1.14.0` or later and the images opt-in header. Signals TypeSafe's expansion "beyond smart-if statements".
- **Longer context** (`TypeSafe-Danger-Zone-Long-Context: true`): the production context limit was an intentional reliability guardrail, now opt-in removable.
- **Jaggedness opt-in**: you can allow TypeSafe to see your queries to help find model failures (they still claim not to train on them).

Access also changed: API keys are now issued directly from the **TypeSafe console** (console.typesafe.ai) rather than by waitlist. For the Spring AI integration above, the primitives and API shape are unchanged — the danger-zone flags are header-level additions to the same `POST /v1/systemone` contract.

## Current documentation check (2026-12-29)

The official TypeSafe documentation now lists **Box** alongside Noul, Choice, and Score. Box responses use normalized image coordinates and require the images opt-in header; the documentation explicitly labels images/Box as not yet production-ready. It also notes that Choice can lean toward the first listed option, so shuffle important option lists and retest. The original Spring Blog URL returned HTTP 404 during this check; use the official TypeSafe references below for the current request and response contract.

## References

- [Spring Blog: Spring AI and TypeSafe Jev — Fast, Cheap, Structured Decisions](https://spring.io/blog/2026-09-21/spring-ai-typesafe-structured-judgment)
- [Dan Vega: Getting Started with Jev in Java and Spring Boot](https://www.danvega.dev/blog/getting-started-jev-java-spring-boot)
- [Jamil: I Built the First Java SDK for Jev (DEV.to)](https://dev.to/jamilxt/i-built-the-first-java-sdk-for-jev-typesafes-system-one-model-2m37)
- [TypeSafe: Introducing System One Models and Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev)
- [Learn Jev: Noul, Choice and Score primitives](https://learnjev.com/tutorials/three-primitives)
- [TypeSafe AI: question primitives](https://docs.typesafe.ai/primitives)
- [TypeSafe AI: Box primitive](https://docs.typesafe.ai/primitives/box)
- [TypeSafe AI: System One HTTP API](https://docs.typesafe.ai/api/system-one)
