---
title: 'Multi-Granular Med-RAG: Parent-Child Chunking with Qdrant Hybrid Search and
  BGE-M3'
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DEV.to Tech News
source_url: https://dev.to/beck_moulton/stop-losing-medical-details-building-a-multi-granular-med-rag-with-qdrant-and-bge-m3-4o96
date: 2026-12-16
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Multi-Granular Med-RAG: Parent-Child Chunking with Qdrant Hybrid Search and BGE-M3

Build a RAG pipeline over dense personal medical histories (PDFs, records) that survives the two classic failure modes: fixed-size chunking splitting a diagnosis across chunks, and small critical facts (a penicillin allergy in a 50-page PDF, "mild cough 2021" vs "chronic cough 2024") being drowned by boilerplate. Two techniques combine: **multi-granular (parent-child) indexing** and **hybrid sparse+dense search**.

Architecture (cascade): raw records → multi-granular chunking (fine: symptoms/entities; coarse: clinical summaries) → BGE-M3 hybrid encoding (dense + sparse vectors) → Qdrant collection → hybrid search → reranker → LLM context injection.

## Prerequisites

Python 3.10+, `qdrant-client`, `sentence-transformers`, `langchain`, `FlagEmbedding`.

## Step 1 — Parent-child chunking

Match on **child** chunks (sentences, precise), feed the LLM the **parent** (paragraph/section, context):

```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
child_splitter  = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=20)

def process_medical_record(text):
    parents = parent_splitter.split_text(text)
    # store child chunks with a parent_id payload; retrieve child -> return parent
    return parents
```

This is small-to-big retrieval: the 200-char children carry the needle (exact surgery date, dosage line); the 1000-char parents carry *why* it happened.

## Step 2 — Qdrant collection with both vector types

One collection stores dense (semantic) **and** sparse (keyword/lexical) vectors — critical for terms like "Hyperthyroidism" that embeddings can blur but exact lexical weights catch:

```python
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, SparseVectorParams, Distance

client = QdrantClient(":memory:")  # local demo; use a server for persistence

client.create_collection(
    collection_name="med_history",
    vectors_config={"dense": VectorParams(size=1024, distance=Distance.COSINE)},  # BGE-M3 dim
    sparse_vectors_config={"sparse": SparseVectorParams()},
)
```

## Step 3 — BGE-M3 encodes both representations in one pass

BGE-M3 (`BAAI/bge-m3`) does dense, sparse (learned BM25-like lexical weights), and multi-vector retrieval from one model:

```python
from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel('BAAI/bge-m3', use_fp16=True)

text = "Patient has a history of hypertension and was prescribed Lisinopril 10mg."
output = model.encode(text, return_dense=True, return_sparse=True)
# output['dense_vecs']       -> 1024-dim vector
# output['lexical_weights']  -> {token_id: weight}
```

## Step 4 — Hybrid retrieval, then rerank

Query both indexes in one batch and fuse (the article stops at batched retrieval — add reciprocal-rank fusion or a reranker before the LLM; see `howto-hybrid-search-bm25-rrf.md` in this folder for the fusion step and `explanation-vector-db-100m-benchmark-qdrant-milvus-pgvector.md` for collection scaling):

```python
from qdrant_client.models import SearchRequest

def hybrid_search(query, collection_name):
    q = model.encode(query, return_dense=True, return_sparse=True)
    return client.search_batch(
        collection_name=collection_name,
        requests=[
            SearchRequest(vector=q['dense_vecs'], limit=5, name="dense"),
            SearchRequest(vector=q['lexical_weights'], limit=5, name="sparse"),
        ],
    )
```

## Why multi-granularity wins (the two payoffs)

1. **Precision** — small child chunks pin exact facts (dates, dosages, allergy mentions).
2. **Context** — parent retrieval gives the LLM the surrounding clinical narrative.
Hybrid search covers the vocabulary axis: sparse catches jargon and med names verbatim, dense catches paraphrased descriptions ("what was my BP trend in 2022?").

Caveats beyond the article: the snippet code is prototype-grade (`search_batch` request payloads need `with_payload=True` and parent-id dereferencing; the article elides the child→parent linking logic). For production medical use the author points at WellAlly's clinical data-engineering guides — treat as promotional; the real gaps to close are evaluation (clinician-in-the-loop), PHI handling, and document/record versioning.

## References

- [DEV.to: Stop Losing Medical Details — Multi-Granular Med-RAG with Qdrant and BGE-M3](https://dev.to/beck_moulton/stop-losing-medical-details-building-a-multi-granular-med-rag-with-qdrant-and-bge-m3-4o96) (primary source)
- [BAAI/bge-m3 on Hugging Face](https://huggingface.co/BAAI/bge-m3)
- [Qdrant hybrid search docs](https://qdrant.tech/documentation/concepts/hybrid-queries/)
