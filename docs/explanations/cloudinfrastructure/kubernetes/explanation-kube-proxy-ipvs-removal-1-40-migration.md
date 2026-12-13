---
title: kube-proxy IPVS Is Dying in 1.40 — Why It Existed and How to Migrate
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes io
source_url: https://kubernetes.io/blog/2026/11/16/ipvs-removal/
date: 2026-12-13
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# kube-proxy IPVS Is Dying in 1.40 — Why It Existed and How to Migrate

Kubernetes SIG Network has scheduled the **removal of the `ipvs` kube-proxy backend in Kubernetes 1.40**. It was deprecated in **1.35** (currently still present, with a deprecation warning). Every IPVS user must plan a migration to the `nftables` or `iptables` backend. The full timeline lives in **KEP-5495**.

## Why the ipvs backend was ever written

It targeted two performance problems of the old `iptables` backend:

- **Data-plane latency**: iptables needed one rule per Service IP, so each new connection was matched against a rule list that was **O(n) in the number of Services**. IPVS fixed this almost automatically because the kernel IPVS subsystem uses **hash tables**, not linear rule lookup.
- **Control-plane latency**: kube-proxy rewrote the *entire* iptables ruleset on every Service/Endpoint change. The processing time, RAM and CPU grew **super-linearly** in the endpoint count — in very large clusters kube-proxy burned **100% of one CPU just processing iptables updates**. IPVS avoided this by not rewriting everything (the IPVS API has no batch-update operation anyway, so incremental updates were forced).

## Why it is being removed anyway

The kernel IPVS API turned out to be a **bad match for the Kubernetes Services API** — the backend never reached 100% feature parity, and its maintainers left the project. Then its own scaling limits emerged:

- No batch-update API: fast for a few small changes, **potentially slower than iptables for many simultaneous changes**.
- IPVS cannot express most Service features, so the backend **fell back to iptables** (partly with `ipset`) for everything beyond basic load-balancing — reintroducing the same scaling and maintenance problems, including Red Hat's plan to remove the iptables API from RHEL entirely.
- The **IPVS "schedulers"** users were excited about barely work: kube-proxy is distributed per-node and nodes **do not share scheduler state**, so even sophisticated schedulers degrade to random selection. The `mh` (Maglev Hashing) scheduler only pays off in Google's two-layer LB architecture, which kube-proxy's design cannot act as either layer of.

Meanwhile the alternatives fixed what made IPVS attractive: the `nftables` backend (introduced 1.29, **GA in 1.33**) has a batch-update API, and the iptables backend now applies **incremental updates (KEP-3453, PR #110268)** instead of full rewrites.

![Diagram 1 — explanation-kube-proxy-ipvs-removal-1-40-migration](explanation-kube-proxy-ipvs-removal-1-40-migration-excalidraw-1.svg)

## Migration mechanics

Switching backends is **mostly a kube-proxy configuration change** (`name: nftables` vs `name: ipvs` in the kube-proxy ConfigMap):

- **To nftables**: update the kube-proxy config and restart the DaemonSet pods.
- **To iptables**: for technical reasons SIG Network recommends **rebooting each node** after changing the configuration, rather than merely restarting kube-proxy.

## Decision guidance

| You are on | Do |
| --- | --- |
| `ipvs` today | Migrate before 1.40; prefer `nftables` |
| `iptables`, small/medium cluster | Fine to stay — incremental updates (KEP-3453) fixed the worst scaling; consider `nftables` anyway |
| `ipvs` for schedulers (mh, lc, ...) | Expect no benefit — per-node schedulers without shared state ≈ random; move logic to a real LB or Service mesh |
| RHEL users with ipvs or iptables | Both are at risk (Red Hat is removing the iptables API); `nftables` is the only long-term option |

## Related notes in this KB

- `explanation-k8s-cluster-architecture-control-plane-workers.md` — where kube-proxy sits in the node architecture.
- `explanation-k8s-v1-38-sneak-peek-breaking-changes.md` — other upcoming breaking changes.

## References

- [Scheduling the removal of the kube-proxy IPVS backend (Kubernetes blog, Dan Winship)](https://kubernetes.io/blog/2026-11-16/ipvs-removal/)
- [KEP-5495: Deprecate IPVS mode in kube-proxy](https://github.com/kubernetes/enhancements/blob/master/keps/sig-network/5495-deprecate-ipvs-mode-in-kube-proxy/README.md)
- [NFTables mode for kube-proxy](https://kubernetes.io/blog/2025-02-28/nftables-kube-proxy/)
- [KEP-3453: Minimize iptables-restore](https://github.com/kubernetes/enhancements/blob/master/keps/sig-network/3453-minimize-iptables-restore/README.md)
