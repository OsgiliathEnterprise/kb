---
title: Cache-Consistent Dynamic Load Balancing for Kubernetes Controllers
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: arXiv
source_url: https://arxiv.org/abs/2608.00454
date: 2026-08-01
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# Cache-Consistent Dynamic Load Balancing for Kubernetes Controllers

## Overview

Kubernetes controllers are the long-running reconcilers that watch cluster objects and act on them. As clusters grow, a single controller instance becomes a bottleneck — but naively scaling controllers across multiple instances creates two hard problems: **reassignment cost** (recording which instance owns which object on every object's labels means rewriting labels proportional to total object count whenever instances join or leave) and **cache consistency** (controllers read only their local informer cache, never the API server, so caches must be explicitly synchronized on reassignment, independently per object kind). This paper presents a method for horizontally scaling Kubernetes controllers that solves both: a two-level hashing scheme with virtual nodes, combined with cache locking and version-identifier synchronization.

## Problem Statement

- Controllers must run as a single instance today, which limits scalability for large clusters
- **Reassignment cost**: a naive design records the owning instance in a label on every object; adding/removing an instance then requires rewriting labels across all objects — O(total objects) API writes per scale event
- **Cache consistency**: controllers never read real data — only their local cache. On reassignment, the receiving instance's cache must be brought up to date, and because caches are managed independently per object kind, updates must be synchronized *across kinds*

## Key Contribution

- **Two-level hash + virtual nodes**: objects map to virtual nodes via a first-level hash; virtual nodes are assigned to instances via consistent hashing; the virtual node identifier is recorded in the object's label (not the instance identity)
- **Cheap reassignment**: when instances change, only the consistent-hashing assignment of virtual nodes is updated — the *label value format* used at retrieval time stays stable, so no object label is ever rewritten
- **Cache lock during reassignment**: the cache is locked until reassignment completes, preventing reads from a stale cache
- **Cross-kind synchronization**: the data store's version identifier is used to synchronize the per-kind caches with each other
- **Implemented and evaluated on Kubernetes**: throughput rises with instance count and reassignment time stays within acceptable bounds

## Technical Approach

1. **Map objects → virtual nodes**: first-level hash of the object; the resulting virtual-node ID is recorded in a label on the object
2. **Assign virtual nodes → instances**: consistent hashing over the virtual-node ring; when instances join/leave, only a small fraction of virtual nodes change ownership (the consistent-hashing property)
3. **Rebalance without rewriting**: because labels store virtual-node identity (stable) rather than instance identity (volatile), scale events never trigger a label-rewrite storm
4. **Lock the cache**: during reassignment, lock the affected caches so no instance reads stale state
5. **Synchronize kinds**: use the data store's version identifier to align the independent per-object-kind caches after reassignment

## Results

- Implemented on Kubernetes and evaluated on real clusters
- Processing throughput increases with the number of controller instances (the core scalability goal)
- Reassignment time remains within acceptable range — the label-rewrite storm is eliminated by design

## Relevance to Our Domain

This is a compact, transferable design pattern for anyone scaling cache-backed workers in Kubernetes:

- **Stable indirection beats volatile identity**: recording a stable virtual identity in object labels — rather than the volatile instance identity — is the key move that makes scale events O(changed virtual nodes) instead of O(all objects). The same pattern applies to any sharded consumer of watch-based systems
- **Cache locking as a first-class operation**: the paper makes explicit that "lock during reassignment" is not an afterthought; any design where workers serve from local caches needs a defined lock/sync protocol around ownership changes
- **Per-kind cache divergence is a real hazard**: independent caches per object kind must be synchronized via a shared version identifier — a subtlety that bites any multi-resource controller

## Industry Alignment — Server-Side Sharded List & Watch (enriched 2026-12-15)

The paper's client-side sharding approach now has a server-side counterpart in upstream Kubernetes: **server-side sharded list and watch** (alpha feature gate) lets each controller instance list/watch only the slice of the UID space it owns, via **shard selectors** — CEL expressions, typically `shardRange(object.metadata.uid, <low>, <high>)`, attached to list/watch/inform operations.

- This removes the "every instance receives every event, then filters" waste that the paper's virtual-node scheme also eliminates — but pushes the partitioning into the API server, so non-owned objects never cross the network at all.
- Client support landed in **Fabric8 Kubernetes Client 7.8** (`withShardSelector(...)` on any list/watch/inform/delete call; requires the alpha feature gate enabled on the cluster).
- Practical takeaway: today, combine both layers — server-side shard selectors to cut watch fan-out, and the paper's stable virtual-node labels so shard *ownership* can move between instances without a label-rewrite storm when the fleet scales.

```java
// Fabric8 7.8: this instance only sees the first half of the UID space
String shard = "shardRange(object.metadata.uid, '0x0000000000000000', '0x8000000000000000')";
client.configMaps().withShardSelector(shard).inform(handler);
```

## References

- Paper: https://arxiv.org/abs/2608.00454
- PDF: https://arxiv.org/pdf/2608.00454
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.00454
- Fabric8 7.8 shard selectors announcement: https://blog.marcnuri.com/fabric8-kubernetes-client-7-8
