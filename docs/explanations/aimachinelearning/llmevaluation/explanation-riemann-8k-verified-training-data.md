---
title: 'Riemann-8K: Mining Lean-Verified Reasoning Data'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.32252
date: 2026-12-28
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Riemann-8K: Mining Lean-Verified Reasoning Data

Riemann-8K is a 2026 paper and project about turning intermediate theorems and unfinished proofs in a Lean formalization into training problems. The paper reports 8,058 demonstrations drawn from 4,139 theorems. The project README describes those demonstrations as covering 4,782 exercises; the exercise count and theorem count are different units and should not be conflated.

## Pipeline

1. Replay the original proof to recover the goal and available facts, then hide the part the model must supply.
2. Have four teacher models propose solutions using the same prompts used for training.
3. Reconstruct each complete proof and check it in Lean against the original statement. The project says it inspects axiom dependencies and allows propositional extensionality, classical choice, and quotient soundness.
4. Remove duplicate conversations and retain distinct verified approaches. The README says 2,561 of the 4,782 exercises have multiple accepted solutions.
5. Fine-tune open-weight models and evaluate them on public theorem-proving benchmarks.

This is verified training data in the sense that each retained formal solution is checked by Lean. It is not, by itself, independent mathematical confirmation of the overall Riemann hypothesis proof described in the paper.

## Reported results

For Qwen3.8-27B, the paper reports pass@4 increasing from 39.34% to 70.49% on miniF2F and from 8.60% to 22.04% on ProofNet. The README's full table also reports DeepSeek-ProverBench pass@4 from 25.64% to 42.31% and FATE-M from 16.22% to 50.68%; average pass@4 rises from 22.45% to 46.38%. Pass@1 is the fraction of attempts accepted by Lean, while pass@4 is the fraction of problems with at least one accepted proof among four samples.

These are the authors' reported comparisons, not results reproduced in this run.

[Excalidraw diagram: proof context, candidate generation, Lean verification, fine-tuning](explanation-riemann-8k-verified-training-data.svg)

## Related notes

- [CFSG and Lean formalization](../../programming/lean/explanation-cfsg-lean-formalization-axiommath.md)
- LLM evaluation index

## References

- [Riemann-8K paper, arXiv:2612.32252](https://arxiv.org/abs/2612.32252)
- [Riemann-8K project repository and results table](https://github.com/waltonfuture/Riemann-8K)
- [arXiv DOI](https://doi.org/10.48550/arXiv.2612.32252)
