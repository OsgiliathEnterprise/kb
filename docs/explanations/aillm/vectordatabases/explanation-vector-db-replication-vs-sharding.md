---
title: 'Vector DB Scale-Out: Replication Halves p99 Where Sharding Does Not'
diataxis: Explanation
domain: AI-LLM
topic: vector-databases
source: Philip Chen (Zilliz) via HackerNews
source_url: https://philipychen.com/writing/replicate-vs-shard/
date: 2026-12-20
keywords:
- knowledge-base
- vector-databases
- AI-LLM
- explanations
---
# Vector DB Scale-Out: Replication Halves p99 Where Sharding Does Not

Intuition says: search is slow → split the index across more machines so each searches less data. Benchmarked on Milvus 3.0.5 and OpenSearch 3.6.0 with 1M vectors (SIFT1M, HNSW, ~98.5% recall@10, two-vCPU AWS workers), that intuition is **wrong for read-heavy workloads whose data already fits on one machine**. The working rule: **replicate when you can, shard when you must.** Diagram: ![Split index vs two full copies](explanation-vector-db-replication-vs-sharding.svg)

## Headline numbers (1M vectors, 1,440 searches/s)

| Layout | p99 |
|---|---|
| 1 machine (1M vectors) | 19.55 ms |
| 2 machines, split index (2 × 500k) | 20.17 ms (slightly *worse*) |
| 2 machines, full copies (2 × 1M) | **9.10 ms (halved)** |

Pushing traffic under a fixed 28 ms p99 target: 1 node passes up to 1,800 QPS; two split nodes buy only ~5% more (1,900 QPS); two full copies stay at ~10 ms p99 through 4,000 QPS — **2.2x sustainable capacity**. OpenSearch showed a similar gulf (splitting actually lowered its passing rate under the target).

## Why splitting makes each search do *more* total work

Toy model: a 10 ms search = 2 ms setup/collect + 8 ms index search. Split in half: each node searches 4 ms but still pays 2 ms setup → 6 ms wall-clock, but **12 ms of aggregate CPU instead of 10 ms**, plus an extra network hop and top-k merge.

Real vector DBs are worse than the toy model because HNSW graph traversal scales ~O(log N): halving the vector count barely shortens graph depth. Even after lowering the search budget `ef` from 95 (one machine) to 67 on each half-sized shard to keep recall matched, the two halves ran a combined budget of 134 vs 95. Isolated Milvus searches (measured via Prometheus `process_cpu_seconds_total`):

| Isolated search | 1 machine p50 | Split p50 | Worker CPU/search |
|---|---|---|---|
| Heavy budget (99.9% recall@10) | 8.20 ms | 6.71 ms (−18%) | 5.90 → 8.34 ms (**+41%**) |
| Ordinary budget (~98.6% recall@10) | 3.86 ms | 4.35 ms (**+13%**) | 2.17 → 3.72 ms (**+71%**) |

Under concurrency that extra CPU becomes queueing delay: at 1,440 QPS the single node ran ~81% CPU, split nodes still sat near 72% each (p99 stuck at ~20 ms), full copies dropped each worker to 45% CPU.

## Fan-out amplifies the tail

Every split query must wait for **both** nodes. If each node independently has a 0.6% chance of exceeding 100 ms (GC pause, OS scheduling, queue contention), a both-nodes query misses 100 ms roughly twice as often (~1.2%) — p99 crosses 100 ms even if medians improved. Splitting only wins at p99 if it cuts per-node tail risk by *more* than the fan-out penalty adds. The classic _Tail at Scale_ (Dean & Barroso) example: hundreds of leaf servers at 10 ms p99 each → hearing from 95% takes 70 ms, waiting for the slowest 5% doubles it to 140 ms.

## Mixed traffic flips the last remaining advantage

Isolated heavy queries were the one case where splitting won. Replay the same stream with 5% of arrivals given a 16x larger HNSW `ef` budget and at 1,440 QPS the advantage flips: two full copies beat the split index on **both** the ordinary 95% and the expensive 5%.

## What to do instead of over-sharding

- **Size shards for capacity, replicas for latency and availability.** Start with the fewest shards that comfortably fit the data, sustain writes, and meet single-query latency; then add replicas for concurrent reads (e.g. 4 shards × 2 replicas, not 8 shards × 1).
- **Operationally, shard count is sticky:** in Milvus and many engines, changing shard count can require redistributing/rebuilding the index; adding/removing replicas is cheap and reversible. This punishes teams that over-shard "just to be safe."
- **Use partition keys for tenant filtering** (e.g. Milvus partition key on company ID → partition pruning skips irrelevant partitions, cutting both query time and total work). But pruning doesn't fix traffic skew: a tenant with 5% of documents and 80% of searches still needs extra replicas for the hot shard.
- **When sharding IS the right tool:** the index no longer fits one machine, a single search is too slow even on an idle machine, or one machine can't keep up with writes.

## Costs of replicating

Each copy holds the full index in memory — fine for 1M vectors, expensive for hundreds of millions of 1,536-dim embeddings in RAM. Replicas do not scale write throughput: every copy still absorbs all updates.

## References

- Original benchmark write-up: [Replicate when you can, shard when you must](https://philipychen.com/writing/replicate-vs-shard/)
- Full methodology, scripts, raw results (incl. OpenSearch): [benchmark repo](https://github.com/philipchen32/search-node-replication-vs-sharding)
- Dean & Barroso, [The Tail at Scale](https://research.google/pubs/the-tail-at-scale/) (CACM 2013)
- Related KB notes: [[explanation-flowshard-out-of-core-gpu-graph-ann]], [[explanation-embeddings-vector-databases-similarity-search]]
