---
title: 'MESH: Towards Efficient and Accurate Multi-Hop Retrieval of Enterprise Information
  for Confidential AI Systems'
diataxis: How-to Guide
domain: ai-machine-learning
topic: rag
source: 'arXiv: MESH: Towards Efficient and Accurate Multi-Hop Retrieval of Enterprise
  Information (arXiv:2612.05915)'
source_url: https://arxiv.org/abs/2612.05915
date: 2026-12-06
keywords:
- knowledge-base
- rag
- ai-machine-learning
- how-to
---
# MESH: Towards Efficient and Accurate Multi-Hop Retrieval of Enterprise Information for Confidential AI Systems

## Overview
MESH (Multi-hop Evidence Search over Hierarchies) is a semantic retrieval framework designed for enterprise question answering where the answer requires chaining facts scattered across several confidential documents, and where those documents are processed by third-party AI systems. The authors protect the knowledge during agentic processing with trusted execution environments (TEEs) and compensate for the TEE's memory and latency penalties with a hierarchy-based retrieval design: documents are compiled into linked "knowledge pages" that keep provenance, and groups of directly linked pages are distilled into navigation summaries indexed with hybrid lexical methods.

## Problem Statement
Connecting information spread across multiple confidential documents to external AI services exposes sensitive enterprise knowledge. TEEs mitigate that exposure but impose two costs that hurt retrieval-heavy agentic pipelines: constrained memory and higher per-step latency for both retrieval and inference. Standard multi-hop RAG agentic loops make many retrieval hops, amplifying exactly those costs.

## How to Build a Confidential Multi-Hop Retrieval Pipeline (per MESH)
1. **Compile sources into linked knowledge pages.** Convert each source document into page units that retain references back to the original text and explicitly record how newly derived facts relate to previously established ones — provenance is structural, not added later.
2. **Build navigation summaries.** Cluster overlapping groups of directly linked pages and summarize each group; index these summaries with hybrid lexical retrieval. Summaries are *navigation aids only* — they are never admissible as answer evidence.
3. **Run an evidence-tracking retrieval agent.** During inference the agent maintains a list of unresolved evidence requirements and uses them to steer a bounded iterative search over the page/summary hierarchy.
4. **Enforce claim grounding.** Every answer claim must resolve to page text the agent actually read; a claim supported only by a summary is invalid and triggers further navigation.
5. **Deploy inside a confidential stack.** Put retrieval in an Intel TDX confidential VM and inference on an NVIDIA H100 in confidential-computing mode; gate storage keys behind remote attestation so data is only released to verified components.

## Key Contribution
- A hierarchy-of-pages + navigation-summaries retrieval architecture tuned for memory-constrained, latency-sensitive TEE execution.
- A hard grounding discipline (claims resolve to read text; summaries navigational only) that curbs hallucinated multi-hop chains.
- A concrete confidential deployment design combining TDX guest VMs, H100 confidential computing, and attestation-gated key release.

## Results
- Highest F1 on HotpotQA (0.798) and highest supporting-page recall on 2WikiMultiHopQA (0.950), competitive with state of the art on answer accuracy.
- Average answering time reduced by 31–35% and retrieval steps by 14–30% relative to compared methods — the metrics that matter inside a TEE budget.

## Relevance to Our Domain
Confidential AI is the natural extension of enterprise RAG when corpora are sensitive and models are third-party. MESH is a reference playbook for combining agentic RAG with TEE-based deployment, and its latency/steps budgeting directly informs how to design agent loops for confidential infrastructure where every hop is expensive.

## References
- Paper: https://arxiv.org/abs/2612.05915
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05915 (citationCount 0 at ingest — paper is days old)
- Related in vault: [[explanation-pacs-fedrag-federated-rag-client-selection]], [[explanation-agentic-rag-grade-rewrite-retry-cap]]
