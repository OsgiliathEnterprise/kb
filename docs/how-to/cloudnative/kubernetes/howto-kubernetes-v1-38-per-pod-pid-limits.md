---
title: Set a per-Pod PID limit in Kubernetes v1.38
diataxis: How-to Guide
domain: cloud-native
topic: kubernetes
source: Kubernetes Blog
source_url: https://kubernetes.io/blog/2026/12/23/kubernetes-v1-38-per-pod-pid-limits/
date: '2026-12-24'
keywords:
- knowledge-base
- kubernetes
- cloud-native
- how-to
---
# Set a per-Pod PID limit in Kubernetes v1.38

Kubernetes v1.38 adds the alpha `PerPodPIDLimit` feature gate and KEP-6063's Pod-level `spec.resources.limits.pids`. This lets an untrusted agent sandbox or CI runner have a smaller PID budget than infrastructure Pods on the same node.

## Prerequisites

- Kubernetes v1.38 or later.
- Enable `PerPodPIDLimit` on both `kube-apiserver` and `kubelet`.
- Linux nodes with cgroup v2. cgroup v1 and Windows nodes reject Pods that set this field.
- The kubelet declares `PerPodPIDLimit` through Node Declared Features, allowing the scheduler to place such Pods only on supporting nodes.

## Configure the Pod

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: agent-sandbox
spec:
  resources:
    limits:
      pids: "512"
  containers:
    - name: agent
      image: sandbox-agent:latest
```

`pids` is limit-only and Pod-level. `spec.resources.requests.pids` and container-level `resources.limits.pids` are rejected. All containers in the Pod share the same PID pool, and the field does not change QoS or scheduler bin-packing. It also cannot be changed through in-place resize.

## Understand the effective limit

The kubelet enforces the lower of the Pod limit and the node's `podPidsLimit`:

- Node limit 4096 and Pod limit 512 produce cgroup `pids.max = 512`.
- Node limit 4096 and Pod limit 8192 produce an effective limit of 4096 and a `PIDLimitCapped` warning event.
- Node limit `-1` means no node-level cap.
- If the Pod omits `limits.pids`, existing node-level behavior is unchanged.

![Diagram 1 — howto-kubernetes-v1-38-per-pod-pid-limits](howto-kubernetes-v1-38-per-pod-pid-limits-excalidraw-1.svg)

Verify the resulting `pids.max` in the Pod's cgroup and inspect Pod events when a requested limit was capped. This is especially useful for fork-bomb containment and for preserving PID headroom for logging, monitoring, and service-mesh Pods.

## Alpha limitations and edge cases

- The accepted `pids` range is **128–16384**. Higher requirements must use the node-level `podPidsLimit` instead.
- `hostPID: true` does not bypass the limit: the Pod cgroup is still capped independently of the shared PID namespace.
- With `cgroupsPerQOS: false`, Pod-level cgroups are not created and the limit is silently not enforced even though the Pod is admitted.
- `LimitRange` defaults and `status.resources` reporting are not available yet. Disabling the feature gate and restarting the kubelet can make running Pods with `limits.pids` fail admission; plan rollback carefully.
- Beta is targeted for v1.39, including default enablement, LimitRange support, enacted-limit status reporting, and stricter node filtering.

## References

- [Kubernetes Blog: Per-Pod PID Limits in Alpha](https://kubernetes.io/blog/2026/12/23/kubernetes-v1-38-per-pod-pid-limits/)
- [PID Limiting concept page](https://kubernetes.io/docs/concepts/policy/pid-limiting/)
- [Feature gates](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/)
- [KEP-6063](https://github.com/kubernetes/enhancements/tree/master/keps/sig-node/6063-pod-level-pid-limit)
