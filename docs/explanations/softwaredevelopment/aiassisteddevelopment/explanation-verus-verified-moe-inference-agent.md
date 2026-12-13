---
title: "From Vibe-Coding to Verified-Coding — LLM Agents + Formal Methods for MoE Inference"
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.16993"
arxiv_id: "2612.16993"
date: 2026-12-13
keywords:
- knowledge-base
- AI-Assisted Development
- Formal Verification
- LLM Agents
- explanations
visibility: public
---

# Vibe-Coding → Verified-Coding: Agentic Generation of Formally Verified Rust for a Sparse-MoE Inference Path

## Overview

This paper is a worked demonstration that an LLM coding agent, placed inside a *formal-methods feedback loop*, can produce **machine-checked proofs of functional correctness** for a performance-critical kernel — something previously assumed to require senior formal-methods engineers. The subject is the expert-dispatch path of **nano-vLLM**, a sparse Mixture-of-Experts LLM serving kernel, written in Rust and verified with **Verus**. The loop is: the agent reads Verus's verifier errors, repairs the code, and iterates until proofs pass, under only minimal human prompting.

## Problem Statement

"Vibe-coding" — LLMs writing code from intent with human testing as the only gate — is untenable in the LLM-inference critical path, where MoE expert dispatch is on the hot path (latency, memory, throughput) and correctness bugs are silently catastrophic. Formal verification can certify such code, but hand-written proofs are expensive and scarce. Open question: can the *proof-producing work itself* be automated without losing soundness?

## Approach

1. **Target**: the expert-dispatch routine in nano-vLLM's sparse-MoE path (Rust).
2. **Specification**: functional-correctness contract for expert routing/weighting, expressed as Verus specifications.
3. **Agent loop**: the LLM agent drafts implementation and proof obligations; Verus's counterexamples/errors are fed back verbatim; the agent revises until the verifier accepts. Human input stays at the spec/intent level ("minimal human prompts").
4. **Performance discipline**: verification did not forfeit speed — the verified kernels' execution times are measured against the unverified implementation.

## Why It Matters for AI-Assisted Dev

- **Proof authorship shifts from human to agent**; the human role contracts to specifying *what* the kernel must guarantee. This is the concrete "verified-coding" workflow replacing vibe-coding.
- It demonstrates the pattern where the **verifier is the reward signal**: unlike RLHF-style code generation, acceptance is soundness-checked, so agent errors can't masquerade as progress.
- Establishes a template for hardening other inference-path components (attention kernels, schedulers, quantization) where a small verified core justifies proof effort.

## Limitations To Note

Functional correctness only — verified against the written specification, not against every performance or security property; the evaluation is a single dispatch kernel, not a whole serving stack.

## Related Notes

- [Agentic DevSecOps for Supply-Chain Security](explanation-agentic-devsecops-supply-chain.md)
- [LLM-Guided Discovery of Heuristics](explanation-llm-guided-heuristic-discovery.md)

## References

- Paper: https://arxiv.org/abs/2612.16993 (Jianzhan Huang, Shengkun Cui; 2026-12-10; 9 pages, 7 figures)
