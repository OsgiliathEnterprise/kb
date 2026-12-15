---
title: KubeCap — Capability Minimization in Kubernetes via Static Analysis and LLM-Assisted
  Rule Inference
diataxis: How-to Guide
domain: cloud-native
topic: kubernetes
source: arXiv
source_url: https://arxiv.org/abs/2608.26699
date: 2026-08-27
keywords:
- knowledge-base
- kubernetes
- cloud-native
- how-to
---
# KubeCap — Capability Minimization in Kubernetes via Static Analysis and LLM-Assisted Rule Inference

## Overview

KubeCap is a framework that automatically computes the **minimal set of Linux capabilities** each containerized workload actually needs, then generates repaired manifests. It bridges two existing research lines — manifest vulnerability detection and capability inference for standalone programs — neither of which directly addresses Kubernetes workloads. Accepted at ISSRE 2026.

## Problem Statement

- Kubernetes lets developers manage Linux capabilities via manifest files, but in practice most projects use default settings or coarse-grained security contexts
- This violates least privilege and enlarges the attack surface of containerized workloads
- Prior work either (a) detects vulnerable patterns in manifests or (b) infers required capabilities for standalone Linux programs — neither produces a minimal capability set *for Kubernetes workloads specifically*

## Key Contribution

- **Empirical baseline**: across three open-source datasets, **74.67% of projects lack any capability configuration** — quantifying how widespread the problem is
- **KubeCap pipeline**: translates deployment specifications into deterministic manifests → locates container entrypoints → performs reachability-guided system call analysis → uses LLM-assisted rule specification to derive syscall–parameter–capability relations from Linux kernel code
- **Automatic repair**: infers the minimal capability set per workload and generates repaired manifests, not just reports

## Technical Approach (step by step)

1. **Normalize** deployment specifications into deterministic manifests (removes configuration ambiguity)
2. **Locate entrypoints** of each container's binary/image
3. **Reachability-guided syscall analysis**: statically trace from the entrypoint to determine which system calls are actually reachable — not just linked
4. **LLM-assisted rule inference**: derive syscall–parameter–capability relations directly from Linux kernel code, using an LLM to help specify rules that map (syscall, parameter values) → required capability
5. **Infer minimal set** per workload and **emit repaired manifests** with the reduced `capabilities` block

## Results

- Evaluated on 10 representative Go-based Kubernetes projects: average capability reduction rate of **54.97%**
- Outperforms rapid type analysis (RTA) and class hierarchy analysis (CHA) baselines while maintaining practical analysis cost
- Empirical study across three datasets establishes the prevalence baseline (74.67% unconfigured)

## Relevance to Our Domain

Directly actionable for Kubernetes security hardening:

- **Least privilege is automatable**: this paper shows capability minimization can be done end-to-end automatically — from manifest to repaired manifest — which makes it a candidate CI/CD gate rather than a one-off audit
- **The LLM-assisted kernel-rule step is the novel ingredient**: static analysis alone (RTA/CHA) under-infers; deriving syscall–parameter–capability relations from kernel source with LLM assistance closes that gap. Worth watching as a pattern for other "infer required permissions from code" problems (e.g., IAM policies, seccomp profiles)
- **74.67% unconfigured** is a useful audit statistic when arguing for capability hardening in your own clusters
- Cross-links: pairs with our cache-consistent controller scaling note (same domain, different concern — this one is the security side of workload configuration)

## Baseline Hardening Until Tooling Exists (enriched 2026-12-15)

While KubeCap-style inference is not yet a commodity CI gate, the platform-level defaults that catch the 74.67%-unconfigured majority today:

- **Pod Security Standards** (`restricted` profile) enforce `capabilities: drop: ["ALL"]` plus seccomp `RuntimeDefault` and non-root at admission time — the coarse-grained safety net KubeCap refines per workload.
- Standard audit query: flag workloads without an explicit `securityContext.capabilities.drop` — the same gap KubeCap's empirical study quantifies.
- KubeCap's repaired manifests are a drop-in refinement: start from `drop: ALL`, then re-add only the per-workload minimal set the tool derives from reachable syscalls.

## References

- Paper: https://arxiv.org/abs/2608.26699
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.26699
- Pod Security Standards: https://kubernetes.io/docs/concepts/security/pod-security-standards/
- Configure a Security Context: https://kubernetes.io/docs/tasks/configure-pod-container/security-context/
