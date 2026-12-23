---
title: 'NACRE: Rethinking Confidential Containers through Native Architectural Support'
diataxis: Explanation
domain: cloud-native
topic: cloud-security
source: arXiv
source_url: https://arxiv.org/abs/2609.03849
date: 2026-09-03
keywords:
- knowledge-base
- cloud-security
- cloud-native
- explanations
---
# NACRE: Rethinking Confidential Containers through Native Architectural Support

## Overview

Linux containers get density and fast lifecycles by sharing the host kernel — but that same design lets a compromised host inspect or modify container state. Existing confidential-computing systems protect either an enclave address space or an entire guest OS, and even recent container-granularity systems bolt on a *separate* protection context. NACRE's position: make a dynamic group of host-managed Linux processes the **architectural** protection unit itself. It is a RISC-V hardware-software co-design where hardware-recognized container identities direct protected traps to an isolated S-mode agent, while an M-mode monitor commits security-sensitive identity, mapping, and page transitions — prototyped by extending QEMU, OpenSBI, Linux, a trusted agent, and runc.

## Problem Statement

- Shared-kernel containers: host compromise ⇒ full container state exposure
- Enclave/VM-granularity TEEs (SGX-style enclaves, confidential VMs) don't match the *container* unit of deployment — you protect more than needed or add a separate protection context that doesn't integrate with runc's lifecycle
- The missing abstraction: a **dynamic group of host-managed processes** as the native architectural protection unit

## Key Contribution

- **Separation of two host authorities**: the host keeps authority to *manage resources* but loses authority to *access or commit protected state* — this is the core design move
- **Hardware-recognized container identities**: protected traps are directed by hardware (not software policy) to an isolated S-mode agent; an M-mode monitor commits identity, mapping, and page transitions
- **Minimal privilege escalation**: the agent delegates services back to host Linux without changing `satp`; services that neither touch private bytes nor modify protected state avoid M-mode entirely — keeping the fast path out of the most-privileged mode
- **Working prototype**: single-container private-memory substrate with covered launch, fault, fork/COW, user-access, and teardown paths across QEMU + OpenSBI + Linux + trusted agent + runc

## Technical Approach

1. Define container identity at the hardware level so trap routing is unforgeable by the host
2. Route protected traps to an isolated S-mode agent (not the host kernel)
3. Commit security-sensitive transitions (identity, mappings, page state changes) through an M-mode monitor
4. Delegate non-privileged services back to host Linux without touching `satp`; keep M-mode out of paths that don't touch private bytes or protected state

## Results

- Five lmbench syscall/pipe metrics: three-run means within **3.5%** of the runc-origin baseline
- Eight nginx object-size means (weighted equally): aggregate throughput **1.9% lower** than plain runc
- Position paper — FPGA evaluation pending at publication time

## Relevance to Our Domain

- **The unit-of-protection mismatch is real**: if you run confidential workloads in containers today, the protection boundary (enclave/VM) and the deployment boundary (container) are different things — NACRE's argument for aligning them is worth tracking as RISC-V AP-TEE matures
- **Authority separation pattern** (manage resources vs. access state) generalizes to any host/guest trust design, including cloud-native attestation flows
- **Overhead data point**: &lt;3.5% syscall overhead and ~2% nginx throughput cost for a single-container private-memory substrate is competitive with existing CVM approaches — relevant when choosing between confidential VMs and native confidential containers
- Ecosystem context: RISC-V AP-TEE task group specs, IBM ACE-RISCV, COFFER TEE — NACRE sits in the same design space but targets container granularity specifically. **Status verified 2026-12-23:** the AP-TEE repository explicitly says its specifications are not ratified and may change, so treat the proposed CoVE application ABI as evolving rather than a finalized standard.

## References

- Paper: Linke Song, Wenhao Wang, Weijie Liu, and Rui Hou, *NACRE: Rethinking Confidential Containers through Native Architectural Support* (arXiv v1, 2026-09-03): https://arxiv.org/abs/2609.03849 — DOI: https://doi.org/10.48550/arXiv.2609.03849. The abstract confirms the authority-separation design, prototype paths, 3.5% lmbench and 1.9% nginx results; the paper is a position paper with FPGA evaluation still pending.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.03849
- RISC-V AP-TEE TG specifications (repository status and proposed CoVE ABI): https://github.com/riscv-non-isa/riscv-ap-tee
- Ecosystem: IBM ACE-RISCV, COFFER TEE
