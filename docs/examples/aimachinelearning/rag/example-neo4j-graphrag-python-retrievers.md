---
title: 'neo4j-graphrag Python Package: Four Retrievers Compared on a Free Local Stack'
diataxis: Example
domain: ai-machine-learning
topic: rag
source: DZone AI/ML
source_url: https://dzone.com/articles/neo4j-graphrag-retrieval
date: 2026-12-08
keywords:
- knowledge-base
- rag
- ai-machine-learning
- examples
---
# neo4j-graphrag Python Package: Four Retrievers Compared on a Free Local Stack

A hands-on exploration of the official `neo4j-graphrag` Python library using **only free components**: a free Neo4j Aura instance + Ollama (`all-minilm` embeddings, 45 MB / 384 dims; `granite4.2:3b` generation, ~2.2 GB, Apache 2.0). It reports what *didn't* work as honestly as what did — the most useful part is the calibration on when graph traversal actually helps retrieval.

## Install and driver setup

```bash
ollama pull granite4.2:3b && ollama pull all-minilm
```

```python
%pip install "neo4j-graphrag[ollama,experimental]==1.21.0" neo4j==6.1.0 --quiet
```

The `ollama` extra adds the Ollama client; `experimental` pulls in knowledge-graph-builder deps. Silence the driver's deprecation spam from the package's internal vector procedure at driver creation (no package patching needed):

```python
driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USERNAME, NEO4J_PASSWORD),
    notifications_disabled_classifications=[
        NotificationDisabledClassification.DEPRECATION
    ],
)
```

Re-runnable reset (constraint-backed indexes can't be dropped directly — drop constraints first):

```python
with driver.session() as session:
    for con in session.run("SHOW CONSTRAINTS YIELD name").data():
        session.run(f"DROP CONSTRAINT `{con['name']}` IF EXISTS")
    for idx in session.run(
        "SHOW INDEXES YIELD name, owningConstraint WHERE owningConstraint IS NULL"
    ).data():
        session.run(f"DROP INDEX `{idx['name']}` IF EXISTS")
    session.run("MATCH (n) DETACH DELETE n")
```

⚠️ Wipes the whole database — dedicated/empty Aura instance only.

Indexes and embeddings:

```python
create_vector_index(driver, VECTOR_INDEX_NAME, label="Article",
                    embedding_property="embedding", dimensions=384,
                    similarity_fn="cosine")
create_fulltext_index(driver, FULLTEXT_INDEX_NAME, label="Article",
                      node_properties=["title", "text"])

embedder = OllamaEmbeddings(model="all-minilm")
# ... write vectors back to nodes, then:
session.run("CALL db.awaitIndexes(300)").consume()
```

## The four retrievers (one `.search()` interface)

| Retriever | Mechanism | Verdict in this test |
|---|---|---|
| `VectorRetriever` | Embed query → top-k vector index | Baseline; tight score clustering, best-matching article missed (45 MB embedder limitation) |
| `VectorCypherRetriever` | Vector top-k, then per-match `retrieval_query` (matched node = `node`, score = `score`) | **Clearest win** — surfaced prerequisites similarity search missed |
| `HybridRetriever` | Vector + full-text fused | **No visible difference** — identical rankings on all 3 queries |
| `Text2CypherRetriever` | LLM writes Cypher (no `top_k` param) | Runnable but 3B model produced valid Cypher answering the *wrong question* |

The graph context that made `VectorCypherRetriever` win was **hand-modeled** `BUILDS_ON` edges (`art-003 GraphRAG → art-002 RAG → art-006 LLM`, 9 edges over 8 `Article` nodes), then traversed per match:

```python
retrieval_cypher = """
RETURN node.title AS title,
       node.text  AS text,
       score,
       [ (node)-[:BUILDS_ON]->(p) | p.title ] AS builds_on,
       [ (node)<-[:BUILDS_ON]-(d) | d.title ] AS built_on_by,
       COLLECT { MATCH (node)-[:BUILDS_ON*1..3]->(p) RETURN DISTINCT p.title } AS all_prerequisites
"""
vector_cypher_retriever = VectorCypherRetriever(
    driver=driver, index_name=VECTOR_INDEX_NAME, embedder=embedder,
    retrieval_query=retrieval_cypher, result_formatter=format_with_context,
)
```

`result_formatter` returns `RetrieverResultItem(content=..., metadata=...)` — content is what the LLM sees, metadata what you print.

Two more from the official catalog worth knowing: **`HybridCypherRetriever`** (hybrid search + a `retrieval_query` like `VectorCypherRetriever`) and **`ToolsRetriever`** (an LLM picks among retrievers — wrap any retriever with `convert_to_tool(name, description, parameter_descriptions)`, steer selection with a custom `system_instruction`; requires an LLM instance, and integrates directly into `GraphRAG(retriever=...)`). Platform note: on **Neo4j 2026.01+** the library auto-routes simple filters to the Cypher `SEARCH` clause with **in-index filtering** (much faster than post-hoc brute-force scanning) — but only if the vector index declares every filtered property via `filterable_properties`; otherwise it falls back to the procedure path with a warning.

## Calibrated observations (the load-bearing part)

- **Graph context only changes answers when the question depends on connections you modeled.** When plain similarity sufficed, the Cypher step added nothing.
- **Hybrid search showed zero benefit at 8 articles** — too small to conclude anything for large corpora.
- **A 3B local model needs supervision at every step**: wrong-question Cypher, claims not in context, extracted relationships absent from the text.
- **Answers vary between runs even at temperature 0** — compare across several runs before concluding.
- **Invisible settings matter**: thinking mode changed both speed and Cypher quality; in the version tested, some options were **not applied on the async path at all**.
- **Hybrid scores are relative** (normalized within one query) — compare rankings, never raw values across queries.

Housekeeping: package was pinned at 1.21.0; latest on PyPI is **1.24.0** (10 Nov 2026; release train: 1.22.0 → 1 Oct, 1.23.0 → 28 Oct, which fixed `VectorCypherRetriever` filters failing with *"Vector Search with filters requires: node_label, embedding_node_property, embedding_dimension"*). The package is the renamed continuation of **neo4j-genai** (deprecated, no longer maintained — migrate); it supports Python 3.10–3.14 and Neo4j ≥5.18.1 / Aura ≥5.18.0, and the vector-index query is approximate nearest-neighbor by design. Natural extensions named in the article: `ToolsRetriever` (LLM picks among retrievers), `SimpleKGPipeline(from_file=True)` for PDF ingestion, external vector-store retrievers (Weaviate/Pinecone/Qdrant), and re-running with `granite4.2:8b`.

## Diagram

![Retriever choice](neo4j-graphrag-retriever-choice.svg)

## References

- **Original article (DZone):** [Neo4j GraphRAG Python Package Feature Exploration](https://dzone.com/articles/neo4j-graphrag-retrieval)
- **Notebook source:** [graphrag-exploration (GitHub)](https://github.com/VeryFatBoy/neo4j/tree/main/graphrag-exploration)
- **Official retriever API docs:** [neo4j-graphrag-python retrievers](https://neo4j.com/docs/neo4j-graphrag-python/current/api.html)
- **RAG user guide (retriever catalog, `ToolsRetriever`, SEARCH-clause in-index filtering):** [User Guide: RAG](https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html)
- **Release history:** [neo4j/neo4j-graphrag-python releases](https://github.com/neo4j/neo4j-graphrag-python/releases)
- **Related KB note:** [How to Build Hybrid RAG Retrieval: BM25 + Vector Search Merged with RRF](../../../how-to/aimachinelearning/rag/howto-hybrid-search-bm25-rrf.md)
