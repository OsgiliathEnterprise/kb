---
title: AWS Lambda eBPF/Rust Flow Logging Architecture
diataxis: Explanation
domain: cloud-infrastructure
topic: aws
source: TheNewStack
source_url: https://thenewstack.io/aws-lambda-ebpf-rust/
date: 2026-09-15
keywords:
- knowledge-base
- aws
- cloud-infrastructure
- explanations
---
# AWS Lambda eBPF/Rust Flow Logging Architecture

AWS Lambda replaced its aging iptables-based packet capture system with a purpose-built pipeline in eBPF and Rust to log every network flow across thousands of Firecracker microVMs per host. The old design broke at Lambda's density for two reasons: **rule explosion** (100k+ iptables rules for 2,000 microVMs, each packet paying a linear tax) and **no IPv6 support**.

## Why the Old Design Failed

The EC2-era system had two parts:
- A kernel-side extension that counted packets and matched them to tenants per flow
- A userspace daemon that read counters, batched records, serialized, and uploaded files

At Lambda's density (thousands of microVMs per bare-metal host), iptables' linear rule walk meant every packet paid a tax proportional to host crowding. Adding more microVMs made each packet slower — the exact opposite of what you want when packing density. The kernel module also couldn't see IPv6, making it untrustworthy for dual-stack workloads.

## Architecture: Three Cooperating Pieces

```
Control plane
  |
  | gRPC over Unix domain socket
  v
Orchestrator (privileged, one per host)
  |
  +-- per network: eBPF capture -> ring buffer -> Rust tagger -> Ion records
```

### Kernel Capture Layer (eBPF)

- Small eBPF programs attached to the `clsact` qdisc on both ingress and egress of each network's virtual devices (4 attach points per network)
- **Observe-only**: every program reads the packet and returns "keep going" — no code path can copy, block, drop, or rewrite a packet
- Per-packet event is ~24 bytes for IPv4: `ip_version`, `protocol`, `direction`, `device_id`, `local_port`, `remote_port`, `flags_and_bytes` (8-bit TCP flags + 24-bit byte count), addresses, timestamp
- Events use a reserve-then-commit ring-buffer sequence, avoiding a syscall copy and per-CPU bookkeeping
- Direction normalization happens in-kernel: "local" always means the sandbox side, so userspace never reasons about direction when grouping flows

### Tagger (Rust, unprivileged)

- One tagger per network, running with **no elevated privileges**
- Single-threaded async runtime: one task reads the ring, another owns flow state, a third writes parcels; the ring is drained with epoll, and only ring-descriptor receipt and Ion serialization use a blocking pool
- Flow map keyed by `(device, five-tuple, tenant_attribution_handle)` — attribution comes from dedicated ring + devices, not from parsing shared traffic
- Serializes completed flows into Amazon Ion records every minute (aligned to top of second), written to temp name → flush → rename for atomic visibility
- Each tagger runs in a few hundred KB RAM against ~1 MB budget

### Orchestrator (privileged, one per host)

- Owns all elevated operations: loading eBPF programs, wiring traffic control, spawning/supervising taggers
- Exposes lifecycle API over Unix domain socket (gRPC): create flows, activate flow, recycle, tear down, health check
- **Create** is heavy (loads eBPF, configures TC, spawns tagger); device attachment is batched when many networks are stood up because it contends for a kernel lock; **Activate** is light (&lt;2 ms p90, &lt;10 ms p99.9) — just hands over metadata and flips to steady-state

## Key Design Decisions

### Ring Buffer Sizing from First Principles

```
ring bytes ≈ 62,500 pps × 0.1 s × ~24 bytes × 2 directions ≈ 300 KB
→ rounded up to 512 KiB (power of two requirement)
```

The floor ensures a guest can't outrun the recorder even at its own maximum packet rate. In production, provisioned more generously (~2 MB) while tuning per-workload values.

### Wakeup Strategy

- Kernel checks ring fill level; only forces wakeup when ring crosses ~1% full
- Userspace won't re-read more than once every 100 ms
- Quiet flows: free (no timer, no polling). Busy flows: read almost immediately via threshold trigger

### Least Privilege via File Descriptor Passing

The taggers hold **zero** elevated privileges. They can't load eBPF or touch traffic control. The orchestrator opens the ring buffer map and hands the open file descriptor to each tagger over a Unix domain socket using `SCM_RIGHTS`. The tagger gets a ready-to-use handle with nothing else. The entire privileged surface is one small process per host.

### Verifier + Formal Verification

- eBPF header parser made a shared subroutine so the verifier proves it once instead of re-proving at every attach point
- IPv6 extension-header walk bounded to fixed hops for termination proof
- Fragmented packets report zero ports/flags (no garbage)
- GSO/GRO super-packets handled correctly for byte counts
- Each eBPF program runs through **CBMC** (formal model checker) during every build, asserting struct layout compatibility

### Kill-or-Reuse Tradeoff

Original design: always destroy tagger on recycle (structurally prevents cross-tenant metadata leakage). Production reality: fork/exec thousands of times caused CPU spikes. Shipped system adds a knob — workloads that reuse networks can reuse the tagger after recycle; strict mode remains available for maximum isolation.

## Results

| Metric | Old (iptables) | New (eBPF/Rust) |
|--------|---------------|-----------------|
| Per-packet cost | Linear in rule count (~100k rules) | Constant-time map lookup |
| IPv6 support | No | Yes, first-class |
| Taggers per host | 1 daemon | Thousands (few hundred KB each) |
| Activate latency | — | &lt;2 ms p90, &lt;10 ms p99.9 |
| Downstream migration | — | Zero (byte-identical Ion output) |

## Transferable Lessons

1. **Observe from outside the hot path** — inline recording becomes a per-packet tax; eBPF lets you watch from the side while expensive work happens elsewhere
2. **Size buffers from real limits** — rate × drain interval × event size is a defensible number, not a guess
3. **Separate tenants at capture time** — dedicated ring + devices means streams never touch; label clean traffic instead of guessing after the fact
4. **Old primitives are underrated** — passing an fd over a socket (SCM_RIGHTS) concentrates privilege in one small place while keeping thousands of processes powerless
5. **Keep the bolt pattern** — byte-for-byte identical output enables zero downstream migration and record-for-record completeness verification

## Context: the broader eBPF-per-cgroup pattern

Lambda's design sits within a well-established eBPF pattern: per-cgroup/cgroup-adjacent hooks (e.g. `BPF_PROG_TYPE_CGROUP_SKB`, available since Linux v4.10) are attached to a workload's cgroup and see packets without a global rule table — the structural reason they avoid iptables' linear rule walk. Relevant ecosystem facts when evaluating this pattern:

- cgroup-SKB programs can **filter and observe but not modify** packets; packet rewriting needs TC/XDP or socket-layer programs instead.
- cgroup BPF programs require **cgroup v2** — they cannot be applied to cgroup v1 hierarchies, a common blocker on older hosts.
- At egress hooks the kernel has already done routing and checksumming, giving the program a clean packet representation — one reason per-cgroup designs are simpler to reason about than netfilter hooks.
- For high-packet-rate observability, socket-filter/cgroup hooks are preferred over touching the physical NIC path, since they scope work to the container/namespace being observed.

## References

- [How AWS Lambda logs every flow across thousands of microVMs per host with eBPF and Rust — The New Stack](https://thenewstack.io/aws-lambda-ebpf-rust/)
- [BPF ring buffer — Linux kernel documentation](https://docs.kernel.org/bpf/ringbuf.html)
- [eBPF ring buffer deep dive — Deep Kondah](https://www.deep-kondah.com/deep-dive-into-ebpf-ring-buffers/)
- [eBPF docs: BPF_PROG_TYPE_CGROUP_SKB program type](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_CGROUP_SKB/)
- [Oracle: Building a Linux firewall with TC and cgroup-SKB (why cgroup hooks beat iptables rules)](https://blogs.oracle.com/linux/ebpf-firewall-tc-and-cgroup-skb)
- [eBPF network observability architecture at high packet rates — KB Technologies](https://www.kbytechnologies.com/security-operations/real-time-ebpf-network-observability-at-scale)

## Related

- [[explanation-k8s-device-management-dra]]
- [[howto-manage-cluster-api-resources-with-headlamp]]
