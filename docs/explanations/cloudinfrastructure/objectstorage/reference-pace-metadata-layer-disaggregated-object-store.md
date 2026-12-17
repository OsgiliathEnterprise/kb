---
title: 'PACE: WAL-based Metadata Layer for Object-Store-Backed Systems'
diataxis: Explanation
domain: cloud-infrastructure
topic: object-storage
source: 'arXiv: PACE: Resolving the Metadata-Layer Tradeoff in Object-Store-Backed
  Systems (arXiv:2612.23372)'
source_url: https://arxiv.org/abs/2612.23372
date: 2026-12-17
keywords:
- knowledge-base
- object-storage
- cloud-infrastructure
- explanations
---
## Grounding note
*2026-12-16 full-text verification (arXiv HTML): the enricher's original note (swapped ID 2612.22825) described a nonexistent design — DHT pointers to on-disk records, Ceph RGW/RADOS, comparison against CephFS (zero occurrences of "Ceph" in the paper). Rewritten from the paper's actual architecture: a write-ahead-log metadata layer on S3-class object stores.*

## Core idea
Object-store-backed systems split data (cheap cloud object stores) from a separate metadata layer, and existing metadata designs sacrifice at least one of **cost, operational simplicity, latency, guarantees**. PACE achieves all four by:
- running the **metadata layer as a write-ahead log (WAL) atop cloud object storage** → low cost, no dedicated metadata cluster, inherits operational simplicity;
- **publishing metadata references optimistically** → reads do not wait on synchronous durable publication, cutting latency.

## Architecture at a glance
| Piece | Design choice |
|-------|---------------|
| Metadata plane | Append-only WAL objects in the object store itself |
| Reference publication | Optimistic: readers resolve recent refs early, with reader-timeout policies bounding staleness |
| Data plane | Composable, including a **composed-quorum** configuration for stronger durability guarantees |
| Consistency | Recoverable via WAL replay; delayed writes absorbed by log structure |

## Evaluation structure (paper sections)
Append latency benefits → end-to-end latency → composed-quorum data plane → cost–latency tradeoff → reader timeout policies → effect of delayed writes → resolution breakdown → push latency and push-to-fetch latency in the versioned collection store (VCS) use case.

## When to use it as reference
Designing a disaggregated analytics/data system on S3-compatible storage where a dedicated metadata service (NameNode/metastore) is the cost or availability bottleneck: WAL-in-object-store + optimistic reference publication is the third design point besides centralized and DHT-style metadata layers.

## Related systems in industry (enriched 2026-12-17 by KB Zookeeper)
PACE's "WAL on object store" move is a convergent pattern across disaggregated storage — useful comparisons when justifying the design:
- **Amazon Aurora** — pioneered using the write-ahead log as the *protocol* between compute and storage in a disaggregated system; storage nodes replay/apply log records rather than receiving pages (transactional.blog notes on disaggregated OLTP).
- **Neon** — WAL records are replayed over the latest image file; pageservers upload materialized image files to S3 and fetch-on-demand (jack van lightly's log-replication disaggregation survey).
- **Databricks Lakebase** (2026) — Postgres built for the agentic era treating the WAL on scalable object storage (S3-class) as the definitive source of truth — the same cost/durability bet as PACE's metadata WAL, applied to the whole log.
- **Google AlloyDB** — durability/availability decoupled: logs durable in regional log storage; log-processing servers (LPS) continuously materialize pages near compute — a managed-service analogue of "recoverable via WAL replay".
- **Milvus / MotherDuck** — metadata store + WAL + object storage as the standard disaggregated backbone; log shipping as the cheap compute-decoupling primitive.
Contrast with open table formats (Iceberg/Delta/Hudi on S3): those keep a *committed metadata tree* (atomic rename / catalog), whereas PACE publishes metadata references *optimistically* from an append-only WAL — trading reader-side staleness bounds for write latency.

## Related
- KB `cloud-infrastructure/object-storage/` (Quorum-based stores), `system-design/distributed-systems-foundations/`

## Source
arXiv:2612.23372 (submitted 2026-12-14). Verified via arXiv API + HTML full text, 2026-12-16.
Enrichment sources (2026-12-17): http://muratbuffalo.blogspot.com/2025/11/disaggregated-database-management.html · https://jack-vanlightly.com/blog/2025/2/19/log-replication-disaggregation-survey-neon-and-multipaxos · https://www.databricks.com/blog/object-storage-wal-lakebase-postgres-agentic-era · https://transactional.blog/notes-on/disaggregated-oltp
