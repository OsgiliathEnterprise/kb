---
title: ZOLTRAAK-SC — Adversarial Evasion of ML-Based Malicious Smart Contract Detectors
diataxis: Explanation
domain: blockchain-web3
topic: smart-contract-security
source: arXiv
source_url: https://arxiv.org/abs/2612.18628
date: 2026-12-14
keywords:
- knowledge-base
- smart-contract-security
- blockchain-web3
- explanations
---
# ZOLTRAAK-SC: Why ML Smart-Contract Detectors Fail Under Realistic Attack

## Overview

Millions of Ethereum contracts deploy monthly, some malicious by design (rug pulls, phishing, Ponzi schemes, honeypots), and ML detectors scanning deployed bytecode are the cheap first line of defense. This paper (UCLouvain, Cloud Large Scale group) shows that line collapses under a *realistic* adversary: an opaque-box attacker who only queries the detector and edits deployed bytecode with behavior-preserving transforms. Against six state-of-the-art detectors plus the FSE'25 LookAhead pipeline, ZOLTRAAK-SC evades **every detector on >90% of contracts on four of five tasks** (83–86% on Ponzi), typically within a few tens of queries. Code: https://github.com/CloudLargeScale-UCLouvain/zoltraak-sc

## Threat Model

- **Goal**: source-target evasion — malicious bytecode B reclassified as benign B′, no source code needed.
- **Knowledge**: opaque-box (no architecture, weights, training data, or gradients); hard-label (class only) or soft-label (with confidence) feedback — models real scanning services like Forta that expose threat scores.
- **Problem-space constraints that make this harder than malware PE/Android evasion**:
  - Syntactic validity (jump targets must resolve to JUMPDEST, must deploy)
  - Behavior preservation (verified by replaying historical transactions)
  - Soft gas budget (added instructions must not break callers' gas limits)
  - **Hard 24 KB EIP-170 size cap** — the perturbation budget ceiling; it ends 65–100% of failed attacks

## Attack Design

- **12 behavior-preserving EVM bytecode transforms** in three families: dead-code injection (push_pop_padding, opcode_mimicry, byte_mimicry), transparent insertion (fake_branch, jumpdest_scatter, sensitive_guard/dilution, live_nops), code rewriting (add_rewrite, selector_split, jump_split, push_extend — two inherited from EVeilM). Each targets a different classifier signal: opcode histograms, byte n-grams, or control-flow graphs.
- **4 optimizers** choosing transform sequences under the query budget: Random, multi-armed bandit (MAB), and genetic algorithm with soft/hard labels (GA). MAB converges on one classifier-specific transform (cheap, poor transfer 0.47); GA mixes transforms per sample (transfer 0.85, but ~7× more added bytecode: 17 KB vs 3 KB).
- **Minimal effective set**: `live_nops` alone reaches 90% of full-catalog ASR on 24/30 (task, classifier) pairs; adding `byte_mimicry` covers the rest.

## Key Results

- Universal evasion: every evaluated detector falls on >90% of contracts on 4/5 tasks (phishing ×2, rug pull, honeypot); 83–86% on Ponzi.
- Evasive samples **preserve behavior** under historical transaction replay at limited extra gas — the malicious logic still works.
- Adversarial samples transfer across architectures — an attacker need not query the production model at all.
- Defenses tested: adversarial training hardens some detectors (HSC, byte-CNN) but not others (ECA never improves); bytecode normalization only helps if unprocessable contracts are flagged, at a false-positive cost.

## Relevance to Our Domain

The KB covers vulnerability management and ML-based detection broadly; this is the clearest demonstration that a detector's *accuracy* is meaningless without an adversarial-robustness evaluation under the domain's hard constraints, especially when the detector's verdict gates an irreversible action (a user transfer). Web3 security teams should adopt the paper's posture: assume opaque-box attackers with transform catalogs, test with the released framework before trusting a detector, and prefer adversarial training with diverse transform samples.

## References

- Paper: https://arxiv.org/abs/2612.18628
- Code: https://github.com/CloudLargeScale-UCLouvain/zoltraak-sc
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18628
- Related: EVeilM (EVM bytecode obfuscation), LookAhead (FSE'25)
