---
title: 'DemenCare: Caregiver-Centric Metrics and Pilot Evaluation for Informal Dementia
  Caregiver Support'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: DemenCare: Caregiver-Centric Metrics and Pilot Evaluation for Informal
  Dementia Caregiver Support (arXiv:2612.41344)'
source_url: https://arxiv.org/abs/2612.41344
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# DemenCare: Caregiver-Centric Metrics and Pilot Evaluation for Informal Dementia Caregiver Support

## Overview

DemenCare is a caregiver-centric evaluation framework for LLM-generated educational support for informal dementia caregivers. It argues that clinical correctness or textual quality alone is insufficient: a response can be accurate yet too abstract, emotionally insensitive, difficult to understand, or unrealistic for home-based care.

## Metrics

The framework defines **ten candidate metrics across five categories**:

- **Safety:** Redirection and Medical Accuracy.
- **Actionability:** Solution-to-Theory Ratio and Practicality.
- **Empathy:** Empathetic Framing and Judgment vs. Supportiveness.
- **Clarity:** Reading Level and Density/Simplicity.
- **Grounding:** Reality Alignment and Emotional Anchoring.

The metrics are a literature-informed candidate rubric, not a validated comprehensive benchmark.

## Pilot evidence and limitations

The paper reports two human rating studies covering **45 answers spanning 25 unique caregiver questions**. The full text describes five raters, all affiliated with the author team: three ADRD-experienced raters and two ADRD-naive raters. AI-generated answers generally received higher ratings than the sampled peer-written answers on most dimensions. RAG answers scored higher on reading level and were otherwise rated similarly, with no gain in empathy or redirection.

The full text also reports low inter-rater agreement: pooled ICC was **0.22** (bootstrap interval 0.15–0.28). The evaluation is hypothesis-generating and does not imply readiness for autonomous clinical deployment.

## Grounding note

On 2026-12-27, the audit corrected the title to the exact arXiv record and replaced the previous unsupported framing around “quantity, consistency, and specificity” with the verified five categories and ten metrics. The pilot sample, rater affiliation, and agreement limitations were added from the official full text.

## Related work

- *MedSafetyBench: evaluating and improving the medical safety of large language models* (2024), [DOI 10.52202/079017-1054](https://doi.org/10.52202/079017-1054): medical-safety evaluation rather than caregiver-centered support.
- *AlzheimerRAG: multimodal retrieval-augmented generation for clinical use cases* (2025), [DOI 10.3390/make7030089](https://doi.org/10.3390/make7030089): clinical scenarios and factual correctness.
- *RAGCare-QA: a benchmark dataset for evaluating retrieval-augmented generation pipelines in theoretical medical knowledge* (2025), [DOI 10.1016/j.dib.2025.112146](https://doi.org/10.1016/j.dib.2025.112146): theoretical medical education rather than home-care feasibility.
- *RAGBench: explainable benchmark for retrieval-augmented generation systems*, [arXiv:2407.11005](https://arxiv.org/abs/2407.11005): general RAG evaluation.

## References

- Paper: Tyler Morris et al., [arXiv:2612.41344](https://arxiv.org/abs/2612.41344).
- OpenAlex: [W7254661637](https://openalex.org/W7254661637); `cited_by_count = 0`, measured on 2026-12-27.
- Semantic Scholar did not return a usable citation count during this audit (HTTP 429).
- Paper-linked dataset: [ZhouLabAI/DemenCare on Hugging Face](https://huggingface.co/datasets/ZhouLabAI/DemenCare).
