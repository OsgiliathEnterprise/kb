---
title: Kuberoot Router — A Full Kubernetes API Server That Runs a Network Router Without
  a Single Container
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: DEV.to Tech News
source_url: https://dev.to/tym83/kubernetes-as-the-linux-kernel-part-3-a-router-on-kubernetes-without-a-single-container-33na
date: 2026-12-04
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kuberoot Router — A Full Kubernetes API Server That Runs a Network Router Without a Single Container

Part 3 of the "Kubernetes as the Linux kernel" series (by Timur Tukaev) covers **kuberoot's router distribution**: a node that runs routing, NAT, firewalling, DHCP and BGP using the **full Kubernetes API server** — with RBAC, audit, watch, optimistic concurrency — but **no containers, no kubelet, no scheduler**. The project lives at [kuberoot-dev/kuberoot](https://github.com/kuberoot-dev/kuberoot) (blog: aenix.io); it builds two distributions, `edge` (a small general-purpose cluster) and `router`.

## Why a router wants the Kubernetes API

A fleet of routers needs: a typed configuration model, validation before a change is applied, access control, a change log, subscriptions to operational state, edit locking, and rollback. The Kubernetes API server provides almost all of that for every resource, in the same form as for workloads:

- Every resource has a schema; the server rejects invalid values before they are stored.
- Permissions can be granted **per resource kind and per verb** (e.g., on-call reads routes but cannot change them).
- Every change goes through the audit log; any resource can be `watch`ed for instant change notification.
- Every object carries a `resourceVersion`; updates against a stale version are rejected — no silent last-writer-wins overwrites.
- `kubectl diff`, **server-side apply, Argo CD and Flux** all work with these resources exactly as with a Deployment, because to them they are ordinary resources.

The idea: take the part of Kubernetes that stores, validates and distributes desired state (API server + datastore) and throw away everything to do with containers. Router configuration becomes a set of Kubernetes resources; a program on the node brings the kernel's network stack in line with them.

## What runs on a router node

The node boots from the same image through the same `kinit` as every other kuberoot distribution, but its profile starts only **five services**:

1. **kine** — serves the etcd API to the API server, keeping data in SQLite.
2. **Kubernetes API server.**
3. **Controller manager**, cut down to the six controllers any API server needs: garbage collector, namespace controller, two service-account/token controllers, root CA publisher (puts the cluster CA into a ConfigMap in every namespace), and ClusterRole aggregation.
4. **Node API.**
5. **kuberoot-router** — the program that makes the node a router.

No kubelet, containerd, kube-proxy or scheduler is started (the binaries remain in the image because all distributions share one root filesystem build). The profile adds two Alpine packages: **dnsmasq** (DHCP + DNS caching) and **bird2** (BGP); kuberoot-router starts both and writes their configuration itself. If one crash-loops, it is restarted with increasing backoff and the crash loop is reported in the matching resource's `status`.

## Nine resources describe the whole router

Resources in the `router.kuberoot.dev` group:

| Resource | Configures |
| --- | --- |
| `Interface` | addresses/MTU of an interface, or a VLAN on a parent |
| `Route` | a static route |
| `NATRule` | source NAT (masquerade) on egress, or port forwarding (DNAT) to a host behind the router |
| `FirewallZone` | zone membership, local reachability, inter-zone forwarding policy |
| `FirewallRule` | accept/drop rules applied before zone policies |
| `DHCPServer` | address assignment on an interface + caching DNS for that network |
| `BGPRouter` | the router's AS number and originated prefixes |
| `BGPPeer` | a BGP session with a neighbor |
| `Safeguard` | commit-confirm: a confirmation window for changes |

A home gateway (uplink `eth0`, LAN `eth1`) is five resources:

```yaml
apiVersion: router.kuberoot.dev/v1alpha1
kind: Interface
metadata: {name: lan}
spec: {link: eth1, addresses: [192.168.10.1/24]}
---
apiVersion: router.kuberoot.dev/v1alpha1
kind: NATRule
metadata: {name: out}
spec: {masquerade: {outLink: eth0, sources: [192.168.10.0/24]}}
---
apiVersion: router.kuberoot.dev/v1alpha1
kind: DHCPServer
metadata: {name: lan}
spec: {link: eth1, rangeStart: 192.168.10.100, rangeEnd: 192.168.10.199}
---
apiVersion: router.kuberoot.dev/v1alpha1
kind: FirewallZone
metadata: {name: wan}
spec: {links: [eth0], input: Drop, management: true}
# ... plus the lan zone
```

## How kuberoot-router applies state to the kernel

- **Interfaces, addresses, MTU, VLANs, routes** are applied through **netlink** (the same kernel interface the `ip` utility uses).
- Routes it creates are marked with a dedicated routing protocol ID, **107** (the `proto` field in `ip route` output); it removes only routes carrying that ID, so it never touches routes added by another program or by the DHCP client on the uplink.
- **Firewall and NAT live in a single nftables table**, replaced as a whole in **one atomic nftables transaction** — the kernel commits the batch at once, so there is never an intermediate state where old rules are gone and new ones are not yet in place.
- Changes are applied as soon as the watch delivers them, **plus a full reconcile every 10 seconds** in case something changed behind its back (desired-state convergence, not event-only application).

## Why this design is interesting

- It is the purest test of "Kubernetes API as machine control plane": RBAC/audit/watch/concurrency for *network state*, with zero workload machinery.
- GitOps tooling (Argo CD, Flux) and `kubectl` become first-class router management tools — vendor CLI languages and hand-typed SSH config give way to typed, validated, audited resources.
- The atomic nftables-table replacement and the protocol-ID route ownership are the two details that make it safe to run against a live kernel without clobbering other network tooling.

The series continues with comparisons against VyOS, OpenWrt, and plain Linux with FRR + nftables, including tests drawn from real outage post-mortems.

![Kuberoot router node architecture](explanation-kuberoot-router-api-server-without-containers.svg)

## References

- [Kubernetes as the Linux kernel, part 3: a router on Kubernetes without a single container (DEV.to / tym83)](https://dev.to/tym83/kubernetes-as-the-linux-kernel-part-3-a-router-on-kubernetes-without-a-single-container-33na)
- [kuberoot-dev/kuberoot (GitHub)](https://github.com/kuberoot-dev/kuberoot)
- [Kubernetes as the Linux kernel — series start (aenix.io blog, Oct 2026)](https://aenix.io/blog/2026/10/kubernetes-as-the-linux-kernel/)
