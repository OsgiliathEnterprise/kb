---
title: Are Multiple AI Agents Smarter than One? Benchmarking Multi-Agent Systems in
  Theoretical Physics and Mathematics
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: arXiv
source_url: https://arxiv.org/abs/2612.38051
date: 2026-12-22
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Are Multiple AI Agents Smarter than One? Benchmarking Multi-Agent Systems in Theoretical Physics and Mathematics

## Overview
MAS-Babel is an open-source evaluation framework for comparing single-model reasoning with multi-agent architectures on theoretical physics and competition mathematics. The study’s central result is not simply that more agents help: accuracy depends on the architecture, the models assigned to roles, and the cost of coordination. The agreement cascade is the most interesting design because it uses disagreement as a signal to escalate to a stronger model.

## Problem Statement
A solver–critic system can improve an answer, but a weak critic can also steer a solver toward an error. Evaluating several architectures on the same scientific problems makes it possible to separate capability gains from coordination overhead and to ask whether agreement is a useful proxy for correctness.

## Key Contribution
- MAS-Babel implements peer review, adversarial review, parallel ensembles, debate, and two agreement-cascade variants.
- The evaluation compares configurations on UGPhysics, Math Odyssey, QFT-Bench, and TPBench, with automated scoring and a manually checked verdict ledger.
- The cascade lets inexpensive models answer independently and invokes a stronger model only when their answers disagree.

## Technical Approach
In the two-model cascade, two inexpensive answers are compared; agreement returns the answer and disagreement triggers the stronger model. The self-agreement variant asks one inexpensive model twice. The paper reports that different models rarely share the same mistakes, whereas repeated samples from one model can reproduce them. Each reported configuration was run twice, and the released ledger supports auditing the final verdicts.

## Results
- Multi-agent systems sometimes outperform single models, with gains generally limited to a few percentage points and as much as 6.7 points on QFT-Bench in the reported comparison.
- The agreement cascade matches or nearly matches the best tested single model at roughly 33–61% of its cost.
- In the paper’s examples, a 3–0 vote was correct 96–98% of the time, while disagreement corresponded to a much lower correctness range of about 55–90%.
- The benchmarks are small and several are nearly solved by the newest models, so the cost–accuracy result should not be generalized to all scientific tasks.

## Relevance to Our Domain
This is a reference for comparing agent topologies by quality and cost rather than by agent count alone. It complements the KB note on single-agent versus multi-agent coordination costs and suggests evaluating heterogeneous-model cascades explicitly.

## References
- Paper: https://arxiv.org/abs/2612.38051
- Code: https://github.com/AndriusT/MAS-Babel
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.38051?fields=title,citationCount,year (citationCount 0 at check)
