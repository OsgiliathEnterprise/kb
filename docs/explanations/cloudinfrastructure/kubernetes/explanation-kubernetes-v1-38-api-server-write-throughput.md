---
title: 'Kubernetes v1.38: Reducing API Server Write Allocations'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes.io
source_url: https://kubernetes.io/blog/2026/12/29/kubernetes-v1-38-api-server-write-throughput/
date: '2026-12-30'
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kubernetes v1.38: Reducing API Server Write Allocations

Kubernetes v1.38 attacks a control-plane bottleneck caused by memory allocation rather than etcd disk throughput. Even a small Pod status change can require the API server to decode, merge, validate, and re-encode the whole object on storage and watch paths. The blog reports allocation factors up to 150 times the original object size for updates.

![Kubernetes API server write path](kubernetes-write-allocation-path.svg)

## Why allocations limit write QPS

The Go runtime can reach a sustained allocation ceiling around 6–8 GB/s per API server replica. At that point, compare-and-swap contention during garbage collection consumes substantial CPU. Raising `GOGC` only provides temporary headroom with larger heaps, and adding replicas still requires each replica to watch etcd and maintain its own watch cache.

During bursts or disruptions, expensive fallbacks can amplify the problem:

- direct etcd lists when the watch cache lags by more than three seconds or lacks a pagination snapshot;
- optimistic-concurrency conflict retries that repeatedly fetch and decode raw objects;
- forced watcher termination followed by costly watch retries or full relists.

The KEP describes a sticky degraded state in which throughput can remain low until external client traffic falls by roughly 2–3 times.

## Main v1.38 improvements

- Overall per-request allocated bytes decreased by 30%; update and patch allocations decreased by 40%, and watch allocations by 73%.
- Watch-list support graduated to GA through KEP-3157, with safer removal of defensive deep copies, streaming cache iterators, indexed filtered events, and reduced previous-object decoding on deletes.
- Server-Side Apply and strategic-merge-patch work skipped unnecessary live conversions and patched only relevant top-level fields.
- `managedFields` strings are shared through Go string interning. KEP-5958 also adds an opt-out for clients and control-plane informers that do not need `managedFields`.
- Declarative validation, scalar boxing, `resource.Quantity.DeepCopy`, and CEL `ObjectVal` changes reduce validation and admission allocations.

The healthy Pod-object write ceiling rose from 1,800 to 4,800 QPS without changing etcd, while API server CPU at 1,000 QPS fell by 54%. The release also reports 5,000-node scale tests reaching 4.5 GB of total Pod resources, up from 1.5 GB in v1.37.

## Operational meaning

The `ConsistentGetFromCache` feature gate, alongside `WatchCacheStallResume`, is Beta and enabled by default in v1.38 `kube-apiserver`; eligible clusters receive the improvements automatically on upgrade. Operators should still monitor write QPS, allocation rate, watch-cache lag, conflict retries, and watch terminations.

Whole-object decoding and encoding remain the main future optimization target. The gains reduce allocation pressure but do not eliminate the fundamental cost of propagating small deltas through whole-object API semantics.

Related existing note: [Kubernetes v1.38 Workload-Aware Scheduling Core](explanation-kubernetes-1-38-workload-aware-scheduling.md).

## References

- [Kubernetes blog: Scaling API Server Write Throughput by Cutting Allocations](https://kubernetes.io/blog/2026/12/29/kubernetes-v1-38-api-server-write-throughput/)
- [KEP-6404: API Server Write Throughput — Reducing Allocations](https://github.com/kubernetes/enhancements/tree/master/keps/sig-api-machinery/6404-apiserver-write-throughput)
- [KEP-3157: Watch Lists](https://github.com/kubernetes/enhancements/tree/master/keps/sig-api-machinery/3157-watch-list)
- [KEP-5958: Client opt-out of `managedFields`](https://github.com/kubernetes/enhancements/tree/master/keps/sig-api-machinery/5958-client-opt-out-managedfields)
