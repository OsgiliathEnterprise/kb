---
title: 'Compilers as decision caches: agent-written optimization passes'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: HackerNews
source_url: https://ianbarber.blog/2026/12/26/why-doesnt-the-compiler-do-that/
date: '2026-12-26'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Compilers as decision caches: agent-written optimization passes

Libraries encode decisions made once for many callers. That generality is valuable, but a generally correct rule may be suboptimal for a specific workload. Agents can discover workload-specific optimizations that a general compiler does not contain.

## Evidence from recent research

- Obaleth can specialize GPU communication kernels when it knows there is one caller; the article reports up to 3.3× NVSHMEM for small messages on H100s.
- In KCert, an agent found a transform that sums a 3D transposed convolution along depth first, turning it into a 2D convolution and reporting about 20× speedup over PyTorch. Hidden tests exposed padding and floating-point errors, so the fast kernel was not necessarily correct.
- KCert then had an agent write the missing compiler pass, its applicability check, and a Rocq proof. Pass search used 41% less cost and was correct 25/25 times versus 21/25 for direct agentic CUDA, although the resulting kernels were slower: 1.63× PyTorch versus 1.76×.
- KVCC examined about 42,000 vLLM and SGLang pull requests, found roughly 50 KV-cache optimization proposals, and merged only eight. This motivates extension points for narrowly scoped passes rather than repeated compiler forks.

## Architectural pattern

Use a general deterministic compiler plus agent-generated candidate passes, each with an applicability predicate, formal or executable proof, hidden tests, and autotuning. The agent proposes; the compiler and verifier decide whether a transformation is legal. This preserves the library's accumulated decisions while allowing specific optimizations without silently rediscovering why older decisions were necessary.

## References

- [Ian Barber: Why doesn't the compiler do that?](https://ianbarber.blog/2026/12/26/why-doesnt-the-compiler-do-that/)
- [KCert: collapse/convolution/transpose/mean applicability pass](https://github.com/UT-InfraAI/kcert/blob/main/docs/passes/expand.collapse_conv_transpose_mean.md)
