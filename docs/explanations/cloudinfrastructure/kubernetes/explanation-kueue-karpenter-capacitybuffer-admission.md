---
title: 'Kueue + Karpenter CapacityBuffers: Quota Is Not Capacity'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes io
source_url: https://kubernetes.io/blog/2026/12/08/kueue-karpenter-capacitybuffers/
date: 2026-12-09
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kueue + Karpenter CapacityBuffers: Quota Is Not Capacity

Kueue v0.21 (Dec 2026) added an **alpha CapacityBuffer admission check** that lets Kueue work with **Karpenter** — previously it could only wait for capacity with Cluster Autoscaler (via ProvisioningRequest, which Karpenter does not implement). The feature closes a scheduling gap for batch and AI/ML workloads on clusters that grow and shrink with demand.

## The problem: admitting against a budget, not against nodes

Kueue admits a workload when its ClusterQueue has enough **quota**. Quota is a *budget* (how much CPU/GPU a team may use), not a statement of how many nodes exist right now. On a demand-scaled cluster, the nodes behind that quota may not exist yet — a team can hold quota for 16 GPUs while the cluster has zero GPU nodes.

When Kueue admits such a workload, the job creates Pods that have nowhere to run. Consequences:

- Pods stay `Pending` while the workload **holds quota other queued workloads could have used**.
- For distributed training (workers only make progress together) it is worse: workers that start first **sit idle on expensive accelerators** waiting for the nodes of the remaining workers.

```
Without CapacityBuffer              With CapacityBuffer (v0.21 alpha)
─────────────────────────           ─────────────────────────────────
Workload → quota ok → ADMIT         Workload → quota reserved → CapacityBuffer created
Pods Pending (no nodes)             Karpenter adds nodes to make room
quota held while pending            buffer reports room → ADMIT
other workloads starve              Pods start on reserved capacity
                                    timeout → quota released, requeue
```

![How it works](explanation-kueue-karpenter-capacitybuffer-admission.svg)

## The mechanism

A `CapacityBuffer` asks an autoscaler to keep room in the cluster for N Pods of a given shape. The admission check sequence:

1. Kueue reserves quota for the workload (as usual).
2. Kueue creates a `CapacityBuffer` for the workload's Pods.
3. Karpenter sees the CapacityBuffer and tries to make room, adding nodes if needed.
4. When Karpenter reports the buffer has room, Kueue admits the workload and the job starts on that capacity.
5. If capacity does not arrive before the timeout, Kueue **releases the quota**, requeues the workload, and retries later.

## Getting started

Requirements: Kueue ≥ v0.21 (alpha APIs + `CapacityBufferACC` feature gate) and Karpenter ≥ v1.14 (alpha `CapacityBuffer` feature gate).

```yaml
apiVersion: kueue.x-k8s.io/v1alpha1
kind: CapacityBufferConfig
metadata:
  name: capacity-buffer-config
spec:
  managedResources:
  - nvidia.com/gpu
  timeoutSeconds: 600   # optional; unset = wait indefinitely
```

Then an `AdmissionCheck` referencing the `kueue.x-k8s.io/capacity-buffer` controller points at that config, and a `ClusterQueue` lists the AdmissionCheck. From then on Kueue waits for Karpenter's capacity before admitting workloads that request GPUs from that ClusterQueue. Set `timeoutSeconds` long enough to cover your node boot time.

## Known alpha limitations (roadmap)

- **Buffer deleted at Pod creation**: Kueue deletes the CapacityBuffer once the workload's Pods exist. *Capped CapacityBuffers* (kubernetes/autoscaler #9774) would count the workload's own Pods against the buffer, keeping it for the workload's lifetime.
- **No common status condition**: each autoscaler reports buffer status its own way; Karpenter can say "room" while nodes are still booting. A shared status condition would report capacity only on nodes ready to run Pods.
- **No "unprovisionable" signal**: Karpenter cannot yet distinguish *temporarily unavailable* from *cannot be provisioned*, so Kueue waits until timeout instead of rejecting (kubernetes-sigs/karpenter #3223).

Design tracked in **KEP-5133**; feedback via the Kueue/Karpenter repos or `#wg-batch` / `#karpenter` on Kubernetes Slack.

## Why it matters

This is the batch-scheduling version of a general pattern: **separate authorization (quota) from physical reservation (capacity)**. Any system that admits work against budgets while a separate autoscaler fulfills reality needs a reservation handshake — the same reasoning behind ProvisioningRequest, and worth applying to job queues on cloud VMs generally.

## References

- **Kueue blog: Kueue Now Works with Karpenter — Capacity-Aware Admission with CapacityBuffers** (kubernetes.io, 2026-12-08): [https://kubernetes.io/blog/2026/12/08/kueue-karpenter-capacitybuffers/](https://kubernetes.io/blog/2026/12/08/kueue-karpenter-capacitybuffers/)
- **CapacityBuffer admission check docs** (kueue.sigs.k8s.io): [https://kueue.sigs.k8s.io/docs/concepts/admission_check/capacity_buffer/](https://kueue.sigs.k8s.io/docs/concepts/admission_check/capacity_buffer/)
- **Karpenter CapacityBuffers concept**: [https://karpenter.sh/docs/concepts/capacitybuffers/](https://karpenter.sh/docs/concepts/capacitybuffers/)
- Related in this KB: `explanation-k8s-device-management-dra.md`, `explanation-ineffective-occupancy-gpu-clusters.md`
