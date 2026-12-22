---
title: 'Netflix Ads Entity Graph: A Real-Time Graph Mirror of Federated Services'
diataxis: Explanation
domain: data-engineering
topic: Data-Architecture-Evolution
source: Netflix TechBlog
source_url: https://netflixtechblog.com/building-a-real-time-ads-entity-graph-68e747e53371
date: 2026-12-22
keywords:
- knowledge-base
- Data-Architecture-Evolution
- data-engineering
- explanations
---
# Netflix Ads Entity Graph: A Real-Time Graph Mirror of Federated Services

Netflix built an Ads Entity Graph to answer questions that cross service boundaries without adding hidden references to every federated GraphQL schema. The graph is a **queryable mirror, not the system of record**. It contained 245 entity types, about 65 million vertices, and 100 million edges, with up to roughly 8,000 element upserts per second.

## Write path

Each entity type has a small Data Mesh pipeline:

1. A keyspace-complete CDC source emits entity keys whenever they change. Replay can therefore backfill a new pipeline, and idempotent upserts make replay safe.
2. A GraphQL enrichment processor (Flink) hydrates each key through the federated API. Embedded value types are expanded inline; references to other keyed entities become stubs containing only their keys.
3. The same Avro record feeds two sinks: Iceberg for history and analysis, and Amazon Neptune for graph traversal.

Neptune uses a labeled property graph queried with Gremlin. Its single-writer architecture scales vertically, while readers can scale horizontally to 15 read replicas.

![CDC enrichment feeding Iceberg and Neptune](netflix-ads-entity-graph.svg)

## Why writes are idempotent

Vertex and edge IDs are deterministic. Entity IDs use domain, type, and key values; value types use parent/position or content hashes; edges use their endpoints and label. The Neptune sink converts records into idempotent `mergeV` and `mergeE` requests. Stub vertices are not overwritten by later full vertices, so independently owned pipelines do not need to coordinate. Netflix adds a GraphQL `@primaryKey` annotation because `@key` alone is not a sufficient identifier when a type has multiple keys.

The article also reports a writer benchmark of about **130,000 graph elements/s** on an `r8g.24xlarge` instance with batch size 50. Rebuilding the roughly 165M-element graph would take about **21 minutes** at that rate with zero contention and sink overhead, so that is an idealized estimate rather than an end-to-end recovery guarantee. The default Iceberg/Neptune consistency check runs every **30 minutes**.

## Real-time means eventually consistent

The article reports about **3 s P50 and 10 s P99** end-to-end visibility in its example, but backlogs can grow during bursts. Its capacity model is:

```text
C ≈ N / (L̄ + S̄eff)
Csafe = C × 0.80
```

Here `N` is processor concurrency, `L̄` is average API processing time, and `S̄eff` includes batch-flush and sink-wait time. In the reported example, maximum capacity was 24.5 events/s, the 80% safe level was 19.6 events/s, and observed load peaked at 22.8 events/s—above the safe level even though it had not exceeded maximum.

The main trade-off is a shared graph dependency with eventual consistency and a single writer. Authorization must be as rigorous as in the source systems, and the graph must contain every relationship needed for an authorization decision. AWS confirms that a Neptune cluster has one primary writer and up to **15 read replicas**, with reads sharing the cluster storage volume and usually little replication lag.

## References

- [Netflix Technology Blog: Building a Real-Time Ads Entity Graph](https://netflixtechblog.com/building-a-real-time-ads-entity-graph-68e747e53371)
- [Amazon Neptune DB clusters and instances](https://docs.aws.amazon.com/neptune/latest/userguide/feature-overview-db-clusters.html)
- [Amazon Neptune](https://aws.amazon.com/neptune/)
- [Apache TinkerPop Gremlin](https://tinkerpop.apache.org/gremlin.html)
