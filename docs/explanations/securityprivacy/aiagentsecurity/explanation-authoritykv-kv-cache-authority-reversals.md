---
title: 'AuthorityKV: Preventing Authority Reversals in KV-Cache Compression'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: AuthorityKV: Preventing Authority Reversals in KV-Cache Compression
  (arXiv:2612.14376)'
source_url: https://arxiv.org/abs/2612.14376
date: 2026-12-10
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# AuthorityKV: Preventing Authority Reversals in KV-Cache Compression

## Overview
KV-cache/prompt compression keeps only the tokens a scorer judges most recent or salient and evicts the rest. This paper shows that compression can silently break the instruction hierarchy: a model that correctly follows the governing system/developer instruction with its full cache can flip to following a conflicting, *lower-authority* instruction (from a user, tool output, or retrieved document) once the cache is compressed. The author names this failure **authority reversal** and proposes AuthorityKV, a training-free eviction rule that fixes most of it at an unchanged token budget.

## Problem Statement
A prompt is not a flat list of tokens — system and developer instructions must override conflicting text from users, tools, and retrieved documents. Score-based compressors ignore this hierarchy. Measured across three instruction-tuned models and three widely used compressors, compression **reverses 2,055 of 7,200 decisions that the uncompressed models get right** — i.e., the optimization itself creates prompt-injection successes that don't exist without it.

## Key Contribution
- Empirical demonstration and naming of compression-induced **authority reversal** as a distinct security failure mode of KV-cache/prompt compression.
- **AuthorityKV**: a drop-in, training-free rule for any score-based compressor, at the same budget, with a three-zone eviction policy:
  1. **Protected spans are kept first** (high-authority instruction spans);
  2. **demoted spans are evicted first** (e.g., detected injected content);
  3. the **original scorer ranks everything in between** — so general compression quality is preserved.
- Signals required are cheap and already available to an orchestrator: **chat roles and source provenance** suffice for the base rule.

## Results
- With only chat roles + source provenance: removes **91%** of the observed reversals.
- Adding a sentence-level injection detector (no annotation needed): **97%**.
- With annotated span boundaries: **all** reversals removed.
- Side benefits: raises system-prompt compliance on **System-IFEval** and stops injected instructions on **LongBench** while keeping the answer itself in the cache.
- Findings hold on a 14B model and under two different tie-breaking rules.
- Accepted to EACL 2027 Main Conference; code and data released on GitHub.

## Why This Matters
Any serving stack that enables KV eviction or prompt compression for long agent sessions is implicitly modifying its prompt-injection defense surface. Cache policy must be treated as a security-critical knob: an optimization meant to save memory can flip the instruction hierarchy. Practical guidance: re-run instruction-hierarchy and injection benchmarks *at the deployed compression budget*, and prefer provenance-aware eviction (role/source metadata the orchestrator already has) over pure attention/recency scores.

## See Also
- [[explanation-agent-runs-in-ring3-aaos-kernel]] — out-of-model enforcement, immune to token-level evictions
- [[explanation-escrow-clean-model-state-authorization]] — authorization on clean model state, unaffected by in-context authority distortions

## References
- Paper: https://arxiv.org/abs/2612.14376 (cs.CL; EACL 2027 Main Conference; 33 pages)
- Code/data: https://github.com/XingjianZhang-dev/AuthorityKV
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14376
