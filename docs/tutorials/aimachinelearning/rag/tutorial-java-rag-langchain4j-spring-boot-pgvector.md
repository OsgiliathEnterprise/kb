---
title: Build a Java RAG and tool-calling demo with LangChain4j
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DZone
source_url: https://dzone.com/articles/java-rag-langchain4j
date: '2026-12-24'
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Build a Java RAG and tool-calling demo with LangChain4j

The DZone example uses Java 25, Spring Boot 4.2, LangChain4j 1.24.1, Caffeine 3.1.8, and optionally PostgreSQL 16 with pgvector. It demonstrates two separate flows; they should not be mistaken for one end-to-end fraud system.

## 1. Configure the application

Use an OpenAI-compatible chat and embedding API, or another provider supported by the configuration. The project exposes `AiProperties`, `AiConfiguration`, and `VectorStoreConfig`; the default vector store is in memory. Caffeine caches recent assistant answers, while Micrometer/Prometheus can expose token-usage metrics.

## 2. Run the policy-document RAG flow

- `KnowledgeIngestor` loads bundled policy text and creates embeddings.
- `/api/assistant/chat` retrieves relevant passages and asks the configured chat model to answer from them.
- `AssistantService` and `AssistantController` form the application and HTTP boundary.

This is the flow that actually uses RAG. To select persistent vector storage, set:

```shell
export SPRING_PROFILES_ACTIVE=pgvector
./mvnw spring-boot:run
```

Docker Compose can instead start PostgreSQL/pgvector and set `SPRING_PROFILES_ACTIVE=pgvector` with database host `pgvector`.

## 3. Run the separate tool-calling flow

`/api/fraud/assess` sends a transaction to `FraudAnalyst`. LangChain4j can call `CustomerTools` to retrieve a sample customer profile and recent transactions, then returns a typed `FraudAssessment` containing risk, confidence, reason, and recommendation.

**Scope boundary:** the current fraud endpoint does not retrieve policy passages through RAG and does not query pgvector. Customer data is hard-coded sample data. The pgvector configuration drops and recreates `knowledge_base` at startup, and the Compose file does not define a persistent volume. A production system would need maintained ingestion, secure data access, audit records, human review, and a deliberate schema/migration strategy.

![Diagram 1 — tutorial-java-rag-langchain4j-spring-boot-pgvector](tutorial-java-rag-langchain4j-spring-boot-pgvector-excalidraw-1.svg)

## References

- [DZone: Java RAG With LangChain4j](https://dzone.com/articles/java-rag-langchain4j)
