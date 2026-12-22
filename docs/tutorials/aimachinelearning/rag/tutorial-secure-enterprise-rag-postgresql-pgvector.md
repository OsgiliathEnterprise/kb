---
title: Build Secure Enterprise RAG with PostgreSQL, pgvector, and AWS Bedrock
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DZone AI/ML
source_url: https://dzone.com/articles/secure-enterprise-rag-with-postgresql
date: 2026-12-22
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Build Secure Enterprise RAG with PostgreSQL, pgvector, and AWS Bedrock

This tutorial implements the security boundary from the DZone Part 1 reference architecture: **document-level authorization must be enforced in PostgreSQL before any chunk is sent to AWS Bedrock**. Vector similarity ranks documents; it does not decide whether a user may read them.

![Secure RAG authorization and retrieval flow](secure-rag-pgvector.svg)

## 1. Establish a trusted identity

Obtain `tenant_id`, `department`, and authorized roles from an OIDC provider or internal policy service. Treat these claims as the only authorization inputs. Never derive tenant, department, or role values from the user's prompt or request body.

## 2. Store chunks, permissions, and embeddings together

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE document_chunks (
    chunk_id BIGSERIAL PRIMARY KEY,
    document_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    department TEXT NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB NOT NULL,
    embedding VECTOR(1024) NOT NULL
);
```

Example permission metadata:

```json
{
  "industry": "life_sciences",
  "document_type": "quality_record",
  "classification": "confidential",
  "department": "Quality Assurance",
  "allowed_roles": ["qa_reviewer", "quality_manager"],
  "tenant_id": "healthcare_org_001",
  "document_version": "2.1"
}
```

Keep frequently filtered attributes such as `tenant_id` and `department` as indexed columns. Variable attributes can remain in JSONB. **Storing `allowed_roles` in JSONB does not enforce authorization by itself**: every retrieval query must include the correct predicates.

## 3. Filter before ranking and truncation

```sql
SELECT
    chunk_id,
    document_id,
    content,
    embedding <=> :query_embedding AS distance
FROM document_chunks
WHERE tenant_id = :tenant_id
  AND department = :department
  AND metadata->'allowed_roles' ? :authorized_role
ORDER BY embedding <=> :query_embedding
LIMIT 5;
```

The `<=>` operator computes cosine distance. The authorization predicates restrict the rows before the authorized set is ranked and truncated to five chunks. For users with multiple roles, use the appropriate OR of role checks or an equivalent JSONB containment test.

## 4. Pass only authorized chunks to Bedrock

Send the query embedding to the retrieval step and place only the returned, authorized chunks into the prompt sent to Amazon Bedrock. Once confidential text enters the model context, a later prompt instruction is not a reliable security boundary.

## 5. Test filtered vector search separately

The article's reference implementation reports five passing Python unit tests, with PostgreSQL integration and Bedrock end-to-end testing still pending. Treat it as an educational reference, not a production-ready deployment.

HNSW and IVFFlat approximate indexes need separate validation under selective permission filters. Depending on the planner and pgvector version, filtering can happen after candidate generation, reducing recall or returning too few rows. Compare exact search, iterative index scans, and filter-column indexes at the expected selectivity and recall target.

## Related

- [Vector Database at 100M Vectors: Why Qdrant, Milvus, and pgvector Diverge on Latency and Filtering](../../../explanations/aimachinelearning/rag/explanation-vector-db-100m-benchmark-qdrant-milvus-pgvector.md)
- How to Harden a RAG Pipeline for Real-World Data

## References

- [DZone: Building Secure Enterprise RAG With AWS Bedrock and PostgreSQL](https://dzone.com/articles/secure-enterprise-rag-with-postgresql)
- [Reference implementation: secure-rag-pgvector-bedrock](https://github.com/selva-git1982/secure-rag-pgvector-bedrock)
