---
title: 'JANUS: Permission-Guided Intrusion Detection in Kubernetes via Cross-Modal
  Association'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: 'arXiv: JANUS: Permission-Guided Intrusion Detection in Kubernetes via Cross-Modal
  (arXiv:2611.36899)'
source_url: https://arxiv.org/abs/2611.36899
date: 2026-11-30
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# JANUS: Permission-Guided Intrusion Detection in Kubernetes via Cross-Modal Association

## Overview

JANUS is a permission-guided intrusion detection method for Kubernetes that fuses **static authorization semantics** (what workloads are allowed to do) with **runtime behavioral evidence** (what they actually do). The result is permission-conditioned node-level anomaly detection on provenance graphs: the same runtime behavior is interpreted differently depending on whether the exercising permission is high-risk. F1 0.3697 / MCC 0.3247 at node level, with ~14.3% fewer false-positive nodes than detection without permission conditioning at comparable recall. (16 pages; arXiv:2611.36899, cs.CR, 27 Nov 2026; submitted to Computers & Security.)

## Problem Statement

The two existing sides of the problem each miss what the other sees:

- **Static RBAC analysis** identifies workloads' effective permissions and potential privilege-escalation paths — but cannot establish whether those permissions are *exercised at runtime*.
- **Runtime intrusion detection** (system calls, provenance graphs) flags anomalous behavior — but lacks the authorization context needed to interpret that behavior *in terms of Kubernetes permissions*, so a benign use of a broad permission looks as suspicious as an abuse of a narrow one.

## Technical Approach

Four-stage pipeline:

1. **Permission extraction** — identify high-risk effective permissions from Kubernetes configurations and extract their **authorization subgraphs**.
2. **Training-pair construction** — build permission-event pairs through **controlled execution** (deliberately exercising permissions) plus **offline Audit verification** (kube-apiserver audit logs as ground truth).
3. **Cross-modal association learning** — a model learns the association between *permission semantics* and *runtime behavior*, producing historical permission evidence for observed events.
4. **Gated residual fusion into provenance graphs** — the historical permission evidence is incorporated into provenance-graph representations via gated residual fusion, enabling **permission-conditioned node-level anomaly detection**.

## Results

- Node-level detection: **F1 = 0.3697**, **MCC = 0.3247**. The authors note MCC accounts for all four outcomes of binary classification and complements F1 under the class imbalance typical of intrusion data (few true intrusions).
- Compared with detection *without* permission conditioning: **~14.3% reduction in false-positive nodes** at comparable recall — the authorization context mostly buys precision, not sensitivity.

## Relevance to Our Domain

- Complements our *KubeCap* note from the opposite direction: KubeCap minimizes the permission surface (static analysis + LLM-assisted rule inference); JANUS detects *abuse of whatever permissions remain*. Together they form reduce-then-detect.
- The controlled-execution + audit-log verification trick is a reusable recipe for labeling permission events without live attacks — applicable to any RBAC-hardening program.
- Relevant to our securing-Kubernetes-for-AI-agent-workloads thread: agent workloads on K8s are exactly the class of workloads whose effective permissions are broad and hard to reason about statically, making runtime authorization-conditioned detection more valuable.

## References

- Paper: https://arxiv.org/abs/2611.36899
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36899
- Related KB notes: [Securing Kubernetes AI Agent Workloads](explanation-securing-kubernetes-ai-agent-workloads.md)
