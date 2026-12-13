---
title: 'MultiVerse: A Trustworthy Tool-Use Benchmark for Real-World Task Delegation
  under Harnesses'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: MultiVerse: A Trustworthy Tool-Use Benchmark for Real-World Task Delegation
  (arXiv:2611.37957)'
source_url: https://arxiv.org/abs/2611.37957
date: 2026-11-30
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# MultiVerse: A Trustworthy Tool-Use Benchmark for Real-World Task Delegation under Harnesses

## Overview

MultiVerse is a benchmark for evaluating LLM agents on the kind of task delegation that actually happens in production: users asking an agent to orchestrate sequences of tool calls across multiple services, with incomplete requests and mid-task instruction changes. What distinguishes it from prior tool-use benchmarks is the explicit treatment of the *harness* — the end-user wrapper (chat loop, CLI, IDE integration) around the model — as a first-class experimental variable, and a methodology for separating genuine agent failures from errors introduced by the evaluation infrastructure itself.

**Authors/venue**: Sohee Yang, Selcuk Gun, Nora Kassner, et al. (28 authors). arXiv:2611.37957, 27 Nov 2026, cs.AI/cs.CL. Project page: https://multiverse-benchmark.com

## Problem Statement

Real-world delegation has four properties that most tool-use benchmarks ignore:

1. **Cross-service workflows** — tasks span multiple services, so the agent must sequence calls across heterogeneous interfaces rather than solve single-tool problems.
2. **Incomplete or constrained requests** — users omit information or impose constraints, so a competent agent must ask clarifying questions and adapt its usual tool/communication behavior to instructions given mid-task.
3. **Harness dependence** — end-user harnesses (the paper names Hermes and OpenClaw as examples) change how models act; a benchmark that tests only the bare model loop cannot predict deployed behavior.
4. **Attribution of failure** — in any agent evaluation, a failed run can be caused by the model, the harness integration, the user simulator, or the verifier. Trustworthy results require distinguishing these sources.

## Benchmark Design (Specification)

| Component | Specification |
|-----------|---------------|
| Environment | Self-contained sandbox simulating **35 real-world services** with **809 tools** |
| Task types | Cross-service delegation; tasks embed behavioral instructions and multi-turn settings |
| User simulator | Reticent user — deliberately withholds information to test whether the agent asks for it |
| Models evaluated | **9 proprietary + 3 open-weight** models |
| Harnesses | 1 bare harness (simple loop) + 4 end-user harnesses |
| Core metric | Mean task success rate per model–harness pair |

## Key Results

- **Best model–harness pair: 70.0% mean success rate**, versus **52.4%** for the best open-weight model — a wide proprietary/open gap on realistic cross-service delegation.
- **Clarification failure is systematic**: in the multi-turn setting, **29.5% of attempts end without the agent ever consulting the user** for information it needed to solve the task. Agents struggle to obtain user-held information even when asking is the only path to success.
- **Instruction-following weaknesses are constraint-specific**: models differ in which behavioral instructions they violate, so aggregate scores hide distinct failure profiles.
- **No consistently best harness**: on average, end-user harnesses perform *nearly identically* to the bare harness, despite large per-combination gains and losses. Harness choice is a model-dependent variable, not a universal modifier.

## Relevance to Our Domain

This is one of the first benchmarks that treats the agent harness as an independent axis of evaluation rather than a fixed artifact — directly relevant to our KB's coverage of agent infrastructure and LLM evaluation methodology. Two findings matter for anyone operating agents in production: (a) the 29.5% "never asked the user" rate is a concrete, measurable regression signal for clarification behavior; (b) the near-zero average harness effect suggests that harness-specific tuning should be done per model, not globally. The infrastructure-attribution methodology (separating agent errors from simulator/verifier errors) is also a reusable pattern for internal evaluation pipelines.

## References

- Paper: https://arxiv.org/abs/2611.37957
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37957
- Project page: https://multiverse-benchmark.com
