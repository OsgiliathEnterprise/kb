---
title: How to Diagnose Kubernetes Resource Contention with PSI Metrics
diataxis: How-to Guide
domain: system-design
topic: Cluster-Management
source: Kubernetes Blog
source_url: https://kubernetes.io/blog/2026/12/01/using-psi-to-diagnose-kubernetes-resource-contention/
date: 2026-12-02
keywords:
- knowledge-base
- Cluster-Management
- system-design
- how-to
---
# How to Diagnose Kubernetes Resource Contention with PSI Metrics

CPU utilization is the first thing people check when a workload slows down, but it cannot tell you whether tasks are *waiting* for CPU. A node running two busy loops on two CPUs looks identical in `kubectl top` to a node running six busy loops on the same two CPUs — yet the amount of waiting differs by orders of magnitude. Linux **Pressure Stall Information (PSI)** measures exactly that waiting, and Kubernetes exposes it through the kubelet with metrics **stable since v1.36**.

## What PSI measures

- `some` — the fraction of time at least one runnable task was stalled. An `avg10` of 25% means that over roughly the last 10 seconds, some task was waiting about a quarter of the time.
- The kernel reports `some` and `full` (all tasks stalled at once) as rolling averages: `avg10`, `avg60`, `avg300`. `avg10` reacts fastest to workload changes; `full` is rarely needed for CPU diagnosis on a normal host (system-wide CPU `full` in `/proc/pressure/cpu` is always zero).

## Reading PSI from the cluster

The kubelet Summary API shows CPU usage and PSI together, for the node and per pod/container:

```bash
kubectl get --raw "/api/v1/nodes/<node-name>/proxy/stats/summary" \
  | jq '{cores: (.node.cpu.usageNanoCores / 1e9), psi: .node.cpu.psi}'
```

Per-pod values live under `.pods[].cpu.psi`. With Prometheus, the same signal per container is available on the kubelet's `/metrics/cadvisor` endpoint as `container_pressure_cpu_waiting_seconds_total`.

## The three diagnostic patterns

A controlled experiment (kind cluster, worker pinned to 2 CPUs) shows why utilization alone misleads:

| Run | Setup | CPU used | CPU pressure (`some.avg10`) | Diagnosis |
| --- | --- | --- | --- | --- |
| A | 1 pod, 2 busy loops on 2 CPUs | 2001m (both cores busy) | **0.33%** | Work fits the CPUs — utilization alone is fine |
| B | 3 pods, 6 busy loops on 2 CPUs | 2001m (identical!) | **99.63%** | More runnable work than CPU — contention |
| C | 1 pod, 2 loops, `cpu: 500m` limit | ~517m of 2 cores (mostly idle) | **75.23%** | Pod throttled by its own limit, not by neighbors |

Key observations:

- In run B, per-pod CPU in `kubectl top` drops to 616–708m each — the low number means *sharing*, not *less demand*. Nothing in `kubectl top` shows the waiting; pod-level PSI does (69% / 99.73% / 99.79%).
- In run C, the node had three quarters of its CPUs idle, yet pressure stayed high because the CFS quota capped the pod. The throttling counter confirms it: `container_cpu_cfs_throttled_periods_total{container="spin"} 1905`. Adding node capacity would not help while the limit stays at 500m.

## Procedure during an investigation

1. **Check utilization and pressure together** (Summary API or cadvisor), for the node *and* the affected pod.
2. Classify the situation:
   - High utilization, low pressure → CPUs busy but work fits; look elsewhere (I/O, downstream calls).
   - High utilization, high pressure → oversubscribed node; review co-scheduled workloads, CPU requests, and placement/bin-packing.
   - Pressure on a pod while the node has spare CPU → check `container_cpu_cfs_throttled_periods_total` / `_seconds_total`; the pod's own limit is the bottleneck.
3. **Do not pick a universal PSI threshold.** A pressure level normal for batch work can be fatal for a latency-sensitive API. Compare against the workload's own baseline and check whether pressure rose in step with latency or queue depth.
4. Correlate with application metrics and traces before concluding — latency can also come from more processing inside the service or slow downstream calls, not just CPU waiting.

## Reproducing the experiment (appendix)

Requirements: Linux host with cgroup v2 and PSI enabled (`stat -fc %T /sys/fs/cgroup` → `cgroup2fs`; `cat /proc/pressure/cpu` shows `some`/`full` lines), Docker, kind, kubectl, jq, ≥4 CPUs. On macOS use Colima: `colima start --profile psi-demo --runtime docker --cpu 4 --memory 8`.

```yaml
# kind-config.yaml — two nodes so the control plane doesn't compete with the test workload
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
```

```bash
kind create cluster --name psi-demo --image kindest/node:v1.36.1 \
  --config kind-config.yaml --wait 180s

# Pin each node (a Docker container) to separate CPUs
docker update --cpuset-cpus="0,1" psi-demo-control-plane
docker update --cpuset-cpus="2,3" psi-demo-worker
docker exec psi-demo-worker nproc     # expect: 2
```

Install metrics-server for `kubectl top` (the `--kubelet-insecure-tls` flag is only acceptable on a local test cluster because kind's kubelet certs are self-signed):

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.8.0/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
```

Workload: a Deployment running `WORKERS` busy loops (`busybox:1.36`, command `sh -c "for i in $(seq $WORKERS); do (while :; do :; done) & done; wait"`), pinned to the worker with a hostname `nodeSelector`. Then:

```bash
# Run A: 2 loops on 2 CPUs
kubectl apply -f spinners.yaml && kubectl rollout status deployment/spinners

# Run B: 6 loops on 2 CPUs
kubectl scale deployment spinners --replicas=3 && kubectl rollout status deployment/spinners

# Run C: 2 loops with a 500m limit — scale to zero and wait ~5 min first so avg10/avg60 decay
kubectl scale deployment spinners --replicas=0 && sleep 300
kubectl set resources deployment spinners --limits=cpu=500m
kubectl scale deployment spinners --replicas=1 && kubectl rollout status deployment/spinners
```

Average the pressure over 12 readings, 10 s apart:

```bash
for i in $(seq 12); do
  kubectl get --raw /api/v1/nodes/psi-demo-worker/proxy/stats/summary \
    | jq '.node.cpu.psi.some.avg10'
  sleep 10
done | jq -s 'add / length'
```

Read throttling counters for run C:

```bash
kubectl get --raw /api/v1/nodes/psi-demo-worker/proxy/metrics/cadvisor \
  | grep -E 'container_cpu_cfs_throttled_(periods|seconds)_total' | grep 'container="spin"'
```

Cleanup: `kind delete cluster --name psi-demo` (and `colima stop --profile psi-demo` on macOS).

Note: because a kind node is a container, its node-level PSI comes from the container's cgroup — that is why node-level CPU `full` can be nonzero in this setup, unlike on a bare host.

## Diagram

![utilization vs pressure diagnostic quadrants](diagram-psi-utilization-vs-pressure.svg)

## References

- [Beyond CPU Utilization: Using PSI to Diagnose Kubernetes Resource Contention (Kubernetes Blog, 2026-12-01)](https://kubernetes.io/blog/2026/12/01/using-psi-to-diagnose-kubernetes-resource-contention/)
- [Understanding PSI metrics (Kubernetes docs)](https://kubernetes.io/docs/reference/instrumentation/understand-psi-metrics/)
- [Kubernetes v1.36: PSI metrics GA](https://kubernetes.io/blog/2026/05/12/kubernetes-v1-36-psi-metrics-ga/)
