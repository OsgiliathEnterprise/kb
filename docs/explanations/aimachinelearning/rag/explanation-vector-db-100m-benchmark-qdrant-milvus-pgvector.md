---
title: 'Vector Database at 100M Vectors: Why Qdrant, Milvus, and pgvector Diverge
  on Latency and Filtering'
diataxis: Explanation
domain: ai-machine-learning
topic: rag
source: DEV.to Tech News
source_url: https://dev.to/grfdsasdvef/qdrant-vs-milvus-vs-pgvector-100m-vector-hann-throughput-and-p99-latency-52gi
date: 2026-12-16
keywords:
- knowledge-base
- rag
- ai-machine-learning
- explanations
---
# Vector Database at 100M Vectors: Why Qdrant, Milvus, and pgvector Diverge on Latency and Filtering

## Overview

A VectorCB v4 open-loop benchmark compared Qdrant 1.12, Milvus 2.5 (standalone and 3-node), and PostgreSQL 17 + pgvector 0.8 on a 100M × 768-dim float32 corpus (~153 GB raw vectors) on identical hardware (3× c6id.4xlarge, 16 vCPU / 32 GB RAM / 1 TB NVMe-backed SSD). Headline: **Qdrant wins single-node throughput and latency consistency; Milvus wins horizontal scalability past ~200M vectors; pgvector wins TCO and transactional guarantees below ~10M vectors and should not run 100M in production.**

## Key Numbers (recall@10 = 0.95)

| Metric | Qdrant 1.12 | Milvus 2.5 | pgvector 0.8 (HNSW) |
|---|---|---|---|
| Unfiltered QPS | 3,850 | 2,780 / 5,400 (cluster) | 38 |
| Filtered QPS (5% selectivity) | 1,240 | 890 / 2,150 (cluster) | 71 |
| p99 latency | 8.4 ms | 21 ms / 9.7 ms (cluster) | 94 ms (2,300 ms under autovacuum) |
| p99.9 latency | 14 ms | 47 ms / 16 ms | 8,100 ms |
| Index build (100M) | 2h 51m | 1h 47m | 31h 40m |
| Steady-state RAM | 11.2 GB | 14.8 GB / 3.9 GB per node (disk-ANN) | 26+ GB |
| Batched insert | 28,000 vec/s | 42,000 vec/s | 1,900 vec/s (WAL-bound) |
| Cold-start latency | 190 ms | 480 ms / 65 ms | 41 s |

Ingestion-to-searchable latency matters for RAG pipelines that query immediately after insert: 12 ms in Qdrant vs 3.1 s at p99 in Milvus cluster (segment sealing adds 2–5 s).

## Why the Latency Distributions Differ: Three Data Paths

![Three data paths at 100M vectors: Qdrant, Milvus, pgvector](vector-db-three-data-paths.svg)

**Qdrant (Rust, single process).** HNSW graph in mmap'd pages, base vectors int8-quantized in RAM (~4× compression) or on disk. The critical design choice is **filterable HNSW**: graph traversal reads payload conditions inline per node, sampling filter cardinality at query-planning time. Filtered QPS at 5% selectivity drops only 3.2× vs unfiltered (vs 6.8× for Milvus standalone).

**Milvus (Go + C++ knowhere core).** Separates growing segments (WAL/in-memory) from sealed segments flushed to object storage (S3/MinIO); QueryNodes read sealed segments over the network, coordinated by etcd (15 s session lease TTL). Distributed throughput is object-storage-bound during flush — co-locating MinIO with the WAL on the same NVMe caused 3.8× write amplification.

**pgvector (Postgres C extension).** HNSW implemented as a Postgres index access method; three structural problems compound at 100M scale:
1. **MVCC bloat**: every UPDATE creates a dead heap tuple and a dead HNSW index entry (tombstones until full VACUUM rebuild). After 20% churn over 30 days the index grew 102 GB → 148 GB and recall dropped to 0.89 because ~40% of traversed nodes were dead.
2. **One process per connection**: no shared traversal cache; 500 concurrent connections pin index pages through shared buffers and thrash a 26 GB working set on a 32 GB box.
3. **Post-filtering**: `WHERE category = 'x' ORDER BY embedding <=> $1 LIMIT 10` scans the graph for `ef_search` candidates first and filters after — at 0.1% selectivity you get zero results despite 10 graph hits. Raising `hnsw.ef_search` inflates p99 linearly. (pgvector 0.8.0's iterative index scans — `hnsw.iterative_scan = strict_order|relaxed_order` — mitigate this, per external write-ups.)

## Operational Findings

- **Qdrant's mmap path is page-cache adversarial**: co-located workloads cause graph-page faults during traversal, visible as p99.9 spikes and 4 KB random-read storms in `iostat -x` (await 0.08 ms → 1.4 ms). Pin to dedicated nodes or use `mlock`-backed config.
- **pgvector index build is `maintenance_work_mem`-bound**: ~24 GB of build memory needed at 100M, or the build degrades to random-insert behavior; the 32 GB-node build took 31h 40m and produced 1.1 TB of WAL.
- **Harness methodology**: closed-loop QPS numbers hide queueing and "lie"; the harness used open-loop load (locust, 50 generators across 3 AZs), real embedding distributions (PCA-whitened MS MARCO) instead of synthetic Gaussians, and brute-force ground truth recomputation.

## Quantization: The Sleeper Result (Qdrant)

| Config | RAM | QPS | p99 |
|---|---|---|---|
| fp32 full precision | 42 GB | 3,850 | 8.4 ms |
| int8 scalar quant + rescore | 11.2 GB | 3,620 | 8.9 ms |
| binary quant + 4× oversample rescore | 6.4 GB | 4,910 | 6.2 ms |
| product quantization x16 | 3.8 GB | 1,140 | 19 ms |

Binary quantization with oversample+rescore beat fp32 on throughput by 28% (graph traversal touches fewer cache lines) at 0.952 measured recall. The same binary-quant + rescore pattern is a documented winning recipe elsewhere (e.g. OpenSearch binary quantization with `oversample_factor`).

## Decision Rule

- **Qdrant on a dedicated node**: corpus between ~1M and ~500M vectors, search-heavy traffic.
- **Milvus/Zilliz**: corpus index exceeds single-node RAM math (~150 GB), billion-scale sharding, or hybrid BM25+vector search needed. Disk-ANN variant (3.9 GB RAM/node, 2.3× p99) is the only tested config that fits 500M vectors on commodity hardware.
- **pgvector**: vectors as a feature of an existing transactional Postgres app under ~10M rows. If a vendor pitches pgvector at 100M, ask for their p99.9 graph.

## Cross-validation against other published benchmarks (enriched 2026-12-16)

How these findings hold up against independent studies — the *directional* patterns replicate; the absolute numbers never do:

- **Seven-system academic study (FAISS, Qdrant, Milvus, Weaviate, Chroma, pgvector, LanceDB; 6 datasets, 15 metrics; arXiv:2608.12812)** confirms the ranking this note uses for the full-DB systems: **Qdrant leads on latency among full databases** (4.55 ms median, tightest P99/P50 ratio 1.85 on SIFT1M), while pgvector shows a tight *relative* tail (ratio 1.63) but a **2.8× on-disk penalty** from Postgres row storage — consistent with the 102 GB index / MVCC bloat story above. FAISS tops raw throughput (866 QPS) only by being an in-process library without DB features. Two warnings from that study generalize: all systems collapse to 0.10–0.45 recall on *unclustered random* vectors (real-embedding recall numbers do not bound worst-case behavior), and untuned default configs systematically understate Milvus/FAISS ceilings.
- **Matched-recall methodology test (Qdrant 1.19 / Weaviate 1.27 / Milvus 2.5 / pgvector on identical HNSW `m=16, efC=200`)** reproduces the pgvector build-time drag (parallel HNSW build was 617 s of an ~11 min pipeline; slowest of the four) and adds one nuance this note's Qdrant-optimism should carry: **Qdrant's background optimizer runs during queries, making its *tail* latency noisy** even when the median is excellent — load-test the tail before committing to a p99/p99.9 SLA. It also shows footprint extremes the 100M run only hints at: Milvus standalone is really three processes (server + etcd + MinIO) and paid ~4× Qdrant's RAM/disk per vector.
- **Where the benchmarks disagree**: smaller 1M-scale studies rank pgvector 2nd on single-thread QPS and one 10-database vendor benchmark puts pgvectoscale well ahead of Qdrant/Milvus at 94% recall. Read that as scope, not contradiction — pgvector is competitive below ~10M and with pgvectoscale's disk-ANN variant; it is the **100M + concurrency + filtering** regime (open-loop QPS, autovacuum overlap, post-filter emptiness) where this note's 38–71 QPS collapse appears. Every study agrees the durable part is the method: pin versions, sweep `ef_search`, and compare latency **at matched recall**, because absolute numbers shift with every release (Milvus has since jumped a major version).

## Related Notes

- [How to Build Hybrid RAG Retrieval: BM25 + Vector Search Merged with Reciprocal Rank Fusion](../../../how-to/aimachinelearning/rag/howto-hybrid-search-bm25-rrf.md)
- [Two-Stage RAG: Semantic Discovery Followed by Entity Validation](explanation-two-stage-rag-semantic-discovery-entity-validation.md)

## References

- Original benchmark article: [Qdrant vs Milvus vs pgvector: 100M Vector HANN Throughput and p99 Latency](https://dev.to/grfdsasdvef/qdrant-vs-milvus-vs-pgvector-100m-vector-hann-throughput-and-p99-latency-52gi)
- Cross-reference on pgvector vs Qdrant filtering and ops: [Encore: pgvector vs Qdrant (2026)](https://encore.dev/articles/pgvector-vs-qdrant)
- pgvector 0.8.0 iterative index scans: [Supabase pgvector HNSW filtering write-up](https://www.datastudios.org/post/supabase-pgvector-embeddings-hnsw-indexes-filtering-and-rag-performance)
- Binary quantization + rescore at scale: [pgvector vs Qdrant 10M benchmark](https://deepakbagada.in/research/pgvector-vs-qdrant-10m-vectors-benchmark-2026)
- Seven-system academic evaluation (FAISS/Qdrant/Milvus/Weaviate/Chroma/pgvector/LanceDB): https://arxiv.org/html/2608.12812
- Matched-parameter latency-at-recall methodology (Qdrant 1.19 / Milvus 2.5 / Weaviate 1.27 / pgvector): https://computingforgeeks.com/qdrant-weaviate-milvus-pgvector/
- Vendor-side 10-database recall-QPS comparison (incl. pgvectoscale): https://mariadb.org/big-vector-search-benchmark-10-databases-comparison/
