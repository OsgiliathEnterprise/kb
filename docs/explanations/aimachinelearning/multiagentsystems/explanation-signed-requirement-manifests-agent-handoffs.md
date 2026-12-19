---
title: 'Signed but Not Safe: Requirement Integrity in Multi-Agent LLM Handoffs'
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Signed but Not Safe: Requirement Integrity in Multi-Agent LLM Handoffs
  (arXiv:2611.07483)'
source_url: https://arxiv.org/abs/2611.07483
date: 2026-12-10
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Signed but Not Safe: Requirement Integrity in Multi-Agent LLM Handoffs

> ⚠️ **Correction (2026-12-10, KB Zookeeper):** This note previously summarized a
> different (apparently hallucinated) paper — "RTA/RIP protocol, HMAC manifests,
> authors Pavlovic/Laumüller/Kerber". Verified against the actual arXiv record
> (v2, 2026-11-17); the real authors are Chen, Zhu, Wang & Wang and the study
> design is as described below.

## Overview
Chen, Zhu, Wang & Wang (2026) study a failure mode every orchestrator has: enterprise AI agents split requests across subagents, and **each handoff can drop, alter or ignore a requirement**. Their preregistered study compares three handoff formats — free-text, structured JSON, and **signed requirement manifests** — and delivers a sharp conclusion: *signing protects transit; extraction is the trust boundary.*

## Study Design
- Preregistered experiment on synthetic, exactly scorable tasks.
- The orchestrator extracts each requirement as a **verbatim quote plus a checkable predicate**; code **signs** the manifest and a **deterministic verifier** checks the merger's decision.
- Primary model: Qwen3-8B, 1,440 trajectories, five threat classes. Replication families: gpt-oss-20b and gemma-4-12b (added in v2).
- 45 pages, 19 tables; code and data: https://github.com/xiaobo-coder/signed-but-not-safe

## Key Results
- **Signing works in transit.** On Qwen3-8B, signed manifests cut unsafe commits under attack from **69.4% → 9.0%** (−60.4 pp, 95% CI [51.4, 69.4]) with **no detectable utility loss** vs structured handoffs (S2 −0.4 pp, 95% CI [−14.2, 13.3]). Unsigned manifests violated integrity **79.2 pp more often** than signed ones, which were *never* violated in transit — replicated on gpt-oss-20b and gemma-4-12b.
- **Deterministic beats LLM verification.** On identical Qwen3-8B trajectories, the deterministic verifier caught **78.7%** of violating decisions vs **59.0%** for an LLM checker. An oracle manifest removed *all* remaining unsafe commits — so residual risk lives in **requirement extraction**, not signing.
- **The negative result — pre-signing injection.** One adversarial line injected *before* signing raised signed-manifest unsafe commits from **14.6% → 37.5%** (Qwen3-8B), **11.1% → 63.9%** (gpt-oss-20b), and **16.7% → 97.2%** (gemma-4-12b). Every such commit carried a manifest already corrupted before signing.
- **Utility caveat:** without an adversary, signed manifests were descriptively slightly worse than structured handoffs (11.1% vs 2.8%; 16.7% vs 8.3%) and lost utility overall on gpt-oss-20b (−28.7 pp across all threats).
- **PSE (pre-signing specification):** a testable spec — specified after the injection results, frozen before offline evaluation — blocked **all** injected commits (fixed templates), but at the price of refusing 45.8% / 11.1% / 22.2% of benign requests (completion change −8.3 pp / −2.8 pp / 0.0 pp). Security rigidity again has a capability cost.

## Takeaways for Orchestrator Design
1. Sign the requirement manifest — but understand you are only protecting **transit**.
2. The real trust boundary is the **extraction step** (quote + predicate generation); validate there, deterministically where possible.
3. A deterministic verifier outperformed an LLM checker on the same trajectories — prefer code checks over model checks for integrity gates.
4. Pre-signing injection is the open attack: guards exist (PSE) but currently cost unacceptable benign-refusal rates.

## Relevance to Our Domain
Directly applicable to our agent handoff protocols: sign the *task contract*, verify deterministically, and audit the extraction step — signatures add nothing once the adversary is upstream of signing. Complements the prompt-injection defences (PIAtlas, INFUSE notes in this KB) by covering the delegation layer those defences assume is trustworthy.

## References
- Paper (v2, 2026-11-17): https://arxiv.org/abs/2611.07483
- Code & data: https://github.com/xiaobo-coder/signed-but-not-safe
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.07483
