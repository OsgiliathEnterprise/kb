---
title: CryptoBench-SC — Verifiable Benchmark of LLM Agents in Symmetric Cryptanalysis
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: CryptoBench-SC — Verifiable Benchmark of LLM Agents in Symmetric Cryptanalysis
  (arXiv:2612.29063)'
source_url: https://arxiv.org/abs/2612.29063
date: 2026-12-20
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# CryptoBench-SC: Benchmark for Verifiable Evaluation of Agents in Symmetric Cryptanalysis

## Overview
Pengyuan Wang, Xutong Mu, Xiao Li, Yuheng Xia, Yiding Zheng, Bo Xu, Xueli Geng, Ke Cheng and Yulong Shen (arXiv:2612.29063, submitted 2026-12-17; cs.CR, cs.AI) introduce a verifiable, **execution-based** benchmark for LLM agents performing *symmetric cryptanalysis* — code-driven attack experiments that end in an interpretable bound on a cipher's security level. Its distinguishing feature is **verifiable evaluation**: because agent runs are stochastic and cryptanalysis has no unit-testable ground truth, correctness judgments are made auditable rather than trusted.

## Benchmark Specification
| Property | Value |
|---|---|
| Task source | **170 tasks** extracted from public cryptanalysis papers, supplementary materials and authors' source code, built via constrained instantiation and self-contained reformulation, with explicit boundaries |
| Reference conclusions | Established per task through recomputation, independent tool replay and expert cross-review |
| Evaluation protocol | **T2E (trajectory-to-evidence)** — extracts traceable evidence from messages, commands, tool results, solver logs and file artifacts; evaluates final answers and process evidence separately without requiring a fixed solution route |
| Evaluated systems | 6 mainstream models × 4 mainstream agent frameworks = 24 configurations |
| Headline result | Best verifiable task-completion rate: **37.1%** |
| Weakest dimension | Bound derivation / proof generation: average **29.3%** |
| Failure mode | Fragmented tool-use patterns limit end-to-end completion |

## Why T2E Matters
Standard agent benchmarks assume checkable outputs. Cryptanalysis agents produce long trajectories (code, experiments, proofs) where a right answer can come from a wrong derivation and vice versa. T2E maps trajectory artifacts to verifiable evidence, and the authors find evaluation *strictness* and *tool-use structure* are the dominant levers on completion rates — a warning that lenient LLM-judge scoring overstates agent research capability.

## Reading the Numbers
- A ~37% ceiling means no current open agent reliably reproduces published cryptanalysis workflows end-to-end.
- The 29.3% bound-derivation average localizes the gap in *mathematical argumentation*, not coding.
- Cross-framework variation (same model, 4 frameworks) shows orchestration design materially changes outcomes.

## Relevance to Our Domain
Serves as lookup material for assessing autonomous-security-research claims (offensive-AI capability baselines) and as a design template for *verifiable evaluation* of agents in domains without unit tests — applicable to vulnerability research and static-analysis agents covered in this KB.

## References
- Paper: https://arxiv.org/abs/2612.29063 — DOI: https://doi.org/10.48550/arXiv.2612.29063 (license: arXiv non-exclusive distribution 1.0)
- Verified against arXiv abstract 2026-12-20 (KB Zookeeper enrichment): 170 tasks, T2E protocol, 24 model×framework configurations, 37.1% best verifiable completion and 29.3% bound/proof average all reproduced exactly; author list corrected (no "Xie" — actual authors Wang, Mu, Li, Xia, Zheng, Xu, Geng, Cheng, Shen)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29063?fields=title,citationCount,year
- Related: [[reference-misconfigbench-agentic-iac-misconfiguration]], [[reference-zerodaybench-ai-agents-exploiting-vulnerabilities]]
