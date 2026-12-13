---
title: 'How to Fix Slow or Flaky Kubernetes DNS: ndots, CoreDNS Timeouts and NodeLocal
  DNSCache'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: DEV.to Tech News
source_url: https://dev.to/florient_4262fab5463a691/slow-or-flaky-kubernetes-dns-tuning-ndots-nodelocal-dnscache-and-coredns-timeouts-2217
date: 2026-12-01
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# How to Fix Slow or Flaky Kubernetes DNS: ndots, CoreDNS Timeouts and NodeLocal DNSCache

## Goal
Eliminate the classic "5-second p99 spike" in pod outbound calls caused by cluster DNS. The symptom is a healthy-looking cluster (p50 ~12 ms) with occasional `connection timed out; no servers could be reached` errors or 2.5 s / 5 s / 10 s stalls — the multiples of glibc's default `timeout:5` resolver setting, almost always a lost UDP DNS packet rather than a slow application.

## Why It Happens
Two compounding effects:

1. **The `ndots:5` tax.** Kubelet writes `options ndots:5` into every `ClusterFirst` pod's `/etc/resolv.conf`. Any name with fewer than 5 dots is tried against *every* search domain first. Resolving `api.stripe.com` (2 dots) produces 4 NXDOMAIN lookups before the real answer — and glibc queries A and AAAA in parallel, so **10 UDP packets per external hostname**.
2. **The conntrack race.** DNS over UDP to a ClusterIP goes through DNAT, so every query creates a conntrack entry. glibc sends A and AAAA from the same source port at nearly the same instant; two packets with the same 5-tuple race to insert the same conntrack entry on different CPUs, one is silently dropped (`insert_failed`), and the resolver waits out `timeout:5`. Musl-based images (Alpine) are worse: no `single-request-reopen` option.

## Step 1 — Measure Before Tuning
Never tune DNS blind. Three measurements identify which fix you need:

```bash
# Queries a pod actually makes (ephemeral debug container in the pod's netns)
kubectl debug -n prod deploy/api -it --image=nicolaka/netshoot --target=api -- bash

# With search-path expansion (what your app does) vs absolute name (trailing dot)
dig +search +stats api.stripe.com | tail -5
dig +stats api.stripe.com. | tail -5

# Crude throughput test — if +search is ~4x slower, ndots is costing you real money
time (for i in $(seq 1 200); do dig +short +search api.stripe.com >/dev/null; done)
```

CoreDNS Prometheus metrics (port `:9153` upstream Kubernetes; OpenShift `dns-default` exposes them via kube-rbac-proxy on `:9154`):

```promql
# p99 server-side latency per CoreDNS instance
histogram_quantile(0.99,
  sum(rate(coredns_dns_request_duration_seconds_bucket[5m])) by (le, pod))

# Fraction of traffic that is pure NXDOMAIN noise from search domains
sum(rate(coredns_dns_responses_total{rcode="NXDOMAIN"}[5m]))
  / sum(rate(coredns_dns_responses_total[5m]))
```

An NXDOMAIN ratio above 50 % is normal-but-wasteful on a default cluster; above 80 % means workloads are resolving external names under `ndots:5`. Check conntrack on the node — any non-zero and *growing* `insert_failed`, or count above ~70 % of max, correlates directly with the 5-second spikes:

```bash
oc debug node/worker-0 -- chroot /host bash -c \
  "conntrack -S | grep -o 'insert_failed=[0-9]*' | cut -d= -f2 | paste -sd+ | bc; \
   sysctl net.netfilter.nf_conntrack_count net.netfilter.nf_conntrack_max"
```

## Step 2 — Fix the Client Side with dnsConfig
`ndots` cannot be changed cluster-wide through an API (kubelet hardcodes 5 for `ClusterFirst` pods), so set it per pod:

```yaml
spec:
  dnsPolicy: ClusterFirst
  dnsConfig:
    options:
      - name: ndots
        value: "2"
      - name: timeout
        value: "1"
      - name: attempts
        value: "2"
      - name: single-request-reopen
```

- `ndots: 2` — short service names still resolve through the search path; `api.stripe.com` goes out as an absolute name. One query instead of five.
- `timeout: 1` + `attempts: 2` — a 5-second stall becomes a 1-second retry. Retrying fast beats failing slowly.
- `single-request-reopen` — glibc only; forces A and AAAA onto separate sockets, killing the conntrack race.

Caveats: musl (Alpine) ignores `single-request-reopen` — prefer glibc-based images for DNS-heavy workloads. If you lower `ndots`, cross-namespace references must use at least the `service.namespace` form. The ideal fix is in the application itself: fully-qualified names with a trailing dot (`payments.billing.svc.cluster.local.`) bypass the search path entirely, and reuse HTTP connections (Go's default short-lived transport re-resolves constantly).

To enforce the default cluster-wide without patching every Deployment, mutate at admission — e.g. a Kyverno `ClusterPolicy` that strategic-merges `dnsConfig.options: ndots=2` into matching Pods (roll out namespace by namespace via `namespaceSelector`, never cluster-wide on day one).

Choosing `dnsPolicy`:
- `ClusterFirst` — the default; right for 99 % of workloads.
- `ClusterFirstWithHostNet` — mandatory for `hostNetwork: true` pods that still need service discovery (forgetting it is a classic bug: the pod inherits the node's resolv.conf and cannot resolve any ClusterIP).
- `None` + explicit `dnsConfig.nameservers` — pods that must talk to a specific resolver (egress proxy, split-horizon corporate DNS).
- `Default` — inherits the node resolver; no cluster service discovery.

## Step 3 — Right-Size and Tune CoreDNS
On OpenShift, tune through the DNS operator CR rather than editing the ConfigMap (the operator reverts manual edits):

```yaml
apiVersion: operator.openshift.io/v1
kind: DNS
metadata:
  name: default
spec:
  cache:
    positiveTTL: 1h
    negativeTTL: 30s   # caches the flood of NXDOMAIN answers from search-path expansion
  logLevel: Normal
  upstreamResolvers:
    policy: Sequential
    protocolStrategy: TCP   # OpenShift 4.14+: removes UDP truncation retries and conntrack races on the CoreDNS→upstream leg
```

On vanilla Kubernetes, edit the `coredns` ConfigMap: ensure `cache 30`, `loop`, `reload`; consider the `autopath` plugin (answers the full search-path sequence in one round trip, at the cost of more memory — test it). Also check sizing: the default 2-replica CoreDNS Deployment on managed Kubernetes is undersized for large clusters; run one replica per ~8 nodes with a `topologySpreadConstraint` across zones, or use `cluster-proportional-autoscaler`.

## Step 4 — Deploy NodeLocal DNSCache (the Structural Fix)
NodeLocal DNSCache runs a CoreDNS instance on every node in the host network, listening on link-local `169.254.20.10` and on the cluster DNS ClusterIP via a dummy interface, with `NOTRACK` iptables rules so **DNS traffic bypasses conntrack entirely**. Cache hits never leave the node; cache misses forward to central CoreDNS over **TCP** on a long-lived connection.

Two deployment modes: changing kubelet's `--cluster-dns` to `169.254.20.10` is the "clean" mode but is not exposed through the OpenShift `KubeletConfig` CRD — use **interception mode**: the node-local cache binds the existing cluster DNS IP locally, so no pod or kubelet change is required (this matches the upstream [NodeLocal DNSCache documentation](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)).

1. Create a second Service pointing at the real CoreDNS pods so the cache has a non-intercepted upstream:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: dns-default-upstream
  namespace: openshift-dns
spec:
  selector:
    dns.operator.openshift.io/daemonset-dns: default
  ports:
    - { name: dns, port: 53, protocol: UDP }
    - { name: dns-tcp, port: 53, protocol: TCP }
```

2. Deploy the `node-local-dns` DaemonSet (`registry.k8s.io/dns/k8s-dns-node-cache`) with a Corefile binding `169.254.20.10` + your cluster DNS IP and `forward . __PILLAR__CLUSTER__DNS__ { force_tcp }`, args `-localip 169.254.20.10,172.30.0.10 -upstreamsvc dns-default-upstream`, `hostNetwork: true`, `priorityClassName: system-node-critical`, and the `NET_ADMIN` capability (replace `172.30.0.10` with your actual cluster DNS IP from `oc get svc -n openshift-dns dns-default -o jsonpath='{.spec.clusterIP}'`; on OpenShift grant the ServiceAccount the privileged SCC).

3. Validate from a workload pod — expect `Query time: 0 msec` on cache hits and `insert_failed` to stop growing:

```bash
kubectl debug -n prod deploy/api -it --image=nicolaka/netshoot --target=api -- \
  dig +stats @172.30.0.10 payments.billing.svc.cluster.local
oc debug node/worker-0 -- chroot /host bash -c \
  "ip addr show nodelocaldns; iptables -t raw -S | grep -c NOTRACK"
```

## Security Hardening (Same Change Window)
- Restrict egress to port 53 with a NetworkPolicy — remember NodeLocal DNSCache makes the destination a link-local node address (`169.254.20.10/32`), which must be allowed explicitly.
- Never leave the CoreDNS `log` plugin on in production (it logs every query name and costs CPU); use it for minutes, not days.
- Pin upstreams to known internal resolvers; use DoT (`forward . tls://1.1.1.1 { tls_servername cloudflare-dns.com }`) where supported.
- Add `bufsize 1232` to CoreDNS server blocks to cap EDNS0 responses and limit amplification/reflection.
- Treat node-local-dns as node-critical infrastructure: dedicated namespace, its own ServiceAccount (never reused), image pinned by digest.
- Monitor NXDOMAIN patterns: a burst of long, random, unique subdomain queries from one pod is DNS tunnelling, not misconfigured `ndots`.

## Key Takeaways
1. Measure first: query count per resolution, CoreDNS p99 and NXDOMAIN ratio, conntrack `insert_failed` — these three numbers tell you which fix applies.
2. `ndots:5` is the default, not the right value. `ndots: 2` + `timeout: 1` + `single-request-reopen` via `dnsConfig` often cuts DNS traffic 60–80 % with zero infrastructure change; enforce it with an admission policy.
3. Fully-qualified names with a trailing dot are free — fix hot paths in application config.
4. Cache aggressively at the right layer: longer `negativeTTL` on CoreDNS kills the NXDOMAIN flood; NodeLocal DNSCache kills the network round trip.
5. NodeLocal DNSCache is the structural fix (removes conntrack from the DNS path, converts cache misses to TCP); interception mode is the practical option on OpenShift.
6. Do these in order and re-measure after each step — the 5-second p99 spikes disappear for good.

## Diagram
![K8s DNS failure chain and fixes](howto-tune-kubernetes-dns-ndots-nodelocal-dnscache-coredns.svg)

## References
- [Slow or Flaky Kubernetes DNS: Tuning ndots, NodeLocal DNSCache and CoreDNS Timeouts (DEV.to)](https://dev.to/florient_4262fab5463a691/slow-or-flaky-kubernetes-dns-tuning-ndots-nodelocal-dnscache-and-coredns-timeouts-2217)
- [Using NodeLocal DNSCache in a Kubernetes Cluster (kubernetes.io)](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)
