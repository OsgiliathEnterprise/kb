---
title: 'Kubernetes v1.38: Workload-Aware Scheduling Core Is Now Beta'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes.io
source_url: https://kubernetes.io/blog/2026-12-17/kubernetes-v1-38-workload-aware-scheduling/
date: 2026-12-18
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kubernetes v1.38: Workload-Aware Scheduling Core Is Now Beta

In v1.38 the entire **Workload-Aware Scheduling (WAS)** core in `kube-scheduler` is in Beta for the first time: gang scheduling and workload-aware preemption (Beta since v1.37) are joined by **topology-aware scheduling** and the **CompositePodGroup API**, both graduating from Alpha. AI/ML training, batch, and other distributed workloads get scheduler semantics that treat a group of Pods as one unit — place all-or-none, keep it topologically close, preempt it as a whole. GA was originally planned for this release but slipped to **v1.39** because preemption work is still in progress.

[explanation-kubernetes-1-38-workload-aware-scheduling.excalidraw](explanation-kubernetes-1-38-workload-aware-scheduling.svg) — the WAS pipeline from controller integration APIs through the PodGroup scheduling cycle, the configurable `PlacementFeasible` extension point, and victim-aware preemption ranking.

## Stage table (v1.38)

| Area | KEP | Stage | Feature gate | Change |
| --- | --- | --- | --- | --- |
| Gang scheduling, Workload & PodGroup APIs | KEP-4671 | Beta | `GenericWorkload` | stays Beta |
| Workload-aware preemption | KEP-5710 | Beta | `GenericWorkload` | PodGroup `preemptionPolicy` field joins Beta |
| Topology-aware scheduling | KEP-5732 | Beta | `TopologyAwareWorkloadScheduling` | from Alpha |
| CompositePodGroup API | KEP-6012 | Beta | `CompositePodGroup` | from Alpha, served in `v1beta1` |
| Controller integration APIs | KEP-6089 | Beta | none of its own | building blocks move to `scheduling.k8s.io/v1` |
| Job controller integration | KEP-5547 | Beta | `WorkloadWithJob` | from Alpha |
| Deployment controller integration | KEP-6276 | Alpha | `WorkloadWithDeployment` | new in v1.38 |

All gates and the `scheduling.k8s.io/v1beta1` API group are **disabled by default**.

## Key engineering changes

### `PlacementFeasible` is now a configurable extension point
During a PodGroup scheduling cycle, Pods are evaluated one by one against a single cluster snapshot; `PlacementFeasible` plugins check after each Pod whether the group can still meet its requirements (the `GangScheduling` plugin uses it to enforce `minCount`, and `minGroupCount` per child group for CompositePodGroups). Because this now covers what `Permit` was used for, **`GangScheduling` no longer implements `Permit`** — it works only through `PreEnqueue` and `PlacementFeasible`.

### Cheaper preemption via victim-aware node ranking
`DefaultPreemption` simulates removing all potential victims, runs the PodGroup algorithm once, then reprieves as many victims as it can. In v1.38 nodes are **ranked by preemption cost** before per-Pod filter/score:

1. Nodes needing no additional evictions rank best (no victims, or victims already "condemned" by earlier Pods of the same group).
2. Others ordered by cost: fewer PDB violations → lower-priority victims → fewer at each priority → less important victim types (single Pods before `all`-mode PodGroups, PodGroups before CompositePodGroups, smaller before larger).
3. Score plugins only break ties within the best rank; ranks are recomputed per Pod.

`DefaultPreemption` now also implements `Reserve` to track condemned victims (auto-enabled with `GenericWorkload`).

### Failure reporting and diagnostics
- Pod `PodScheduled` condition just points at the group (`parent pod group "training-workers" is unschedulable`); details are reported once on the PodGroup's `PodGroupInitiallyScheduled` condition, including how close a gang got to `minCount` (scheduled / unschedulable / not-evaluated counts).
- New `PodGroupError` reason separates configuration errors (mixed `schedulerName`, mismatched `priority`/`preemptionPolicy`) from capacity problems.
- Metrics: `entity` label (`podgroup`/`compositepodgroup`) added to `scheduler_podgroup_*` metrics; the `type` label of `scheduler_queued_entities` / `scheduler_queue_incoming_entities_total` is **renamed to `entity`** — update dashboards/alerts before upgrading.

### Gotcha for controller authors
`kube-scheduler` identifies a PodGroup by namespace+name. Replacing a PodGroup with the same name but a different scheduling policy can place Pods under the wrong policy — derive the runtime PodGroup name from the owning object's UID.

## Enabling it (test clusters)

```
# kube-apiserver, kube-controller-manager
--feature-gates=GenericWorkload=true,TopologyAwareWorkloadScheduling=true,CompositePodGroup=true,WorkloadWithJob=true,WorkloadWithDeployment=true

# kube-scheduler
--feature-gates=GenericWorkload=true,TopologyAwareWorkloadScheduling=true,CompositePodGroup=true
```

Controller authors: building blocks live in `k8s.io/api/scheduling/v1`; the `workloadbuilder` library is in `k8s.io/component-helpers`.

**Upgrade from v1.37:** remove any `GangScheduling` entry under `plugins.permit.enabled` in a custom `KubeSchedulerConfiguration` or `kube-scheduler` fails to start.

## References

- [Kubernetes blog: v1.38 Workload-Aware Scheduling Core Is Now Beta](https://kubernetes.io/blog/2026-12-17/kubernetes-v1-38-workload-aware-scheduling/)
- [KEP-4671: Gang Scheduling Support in Kubernetes](https://www.kubernetes.dev/resources/keps/4671/)
- [KEP-5710: Workload-aware preemption](https://www.kubernetes.dev/resources/keps/5710/)
- [KEP-5732: Topology-aware workload scheduling](https://www.kubernetes.dev/resources/keps/5732/)
- [PodGroup scheduling concepts](https://kubernetes.io/docs/concepts/scheduling-eviction/podgroup-scheduling/)
