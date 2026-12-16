---
title: 'RadAIBench: Why 90% Checklist Scores Collapse to 81-95% Major-Error Rates
  on Full CT Reports'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Evaluation
source: HackerNews
source_url: https://radaibench.org/articles/why-impressive-radiology-ai-scores-fall-apart-on-real-ct-reports/
date: 2026-12-16
keywords:
- knowledge-base
- LLM-Evaluation
- AI-LLM
- explanations
---
# RadAIBench: Narrow Checklist Scores vs Full-Report Reality

RadAIBench is an independent, blinded public benchmark (built by a practising radiologist, Dr Mark Bekhit, FRANZCR) comparing 8 frontier and medical-specialist AI models across 356 scans (X-ray, CT, MRI) plus real radiologist dictation. Its headline result is a **general lesson in evaluation design**: a model can ace a narrow checklist and still be unsafe at the open-ended task the checklist was supposed to proxy.

## The core finding: task framing decides the verdict

Given a **narrow yes/no checklist** (6 findings), frontier models look clinically impressive — ~90% fracture detection on limb X-rays, strong AUC on obvious findings like pleural effusion and cardiomegaly.

Asked instead to write a **full clinical CT report** from 70 paired Chest/Abdominal CTs (48 axial slices as 12 contact sheets, High reasoning effort; NVIDIA's native-3D NV-Reason-CT got the full 3D volumes), with an automated clinical judge comparing against the original radiologist report:

| Model | Checklist AUC (abdomen/chest) | Major error rate on full reports | Missed findings/scan | False findings/scan |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra (High) | 0.900 / 0.819 | **81.4%** (13/70 clean) | 1.4 | 0.9 |
| Claude Fable 5.2 (High) | 0.889 / 0.770 | **88.6%** (8/70 clean) | 1.6 | 2.1 |
| GPT-6.2 Astra (High) | 0.830 / 0.824 | **90.0%** (7/70 clean) | 1.4 | 0.9 |
| Gemini 4 Neon (High) | 0.792 / 0.796 | **92.9%** (5/70 clean) | 1.8 | 1.6 |
| NV-Reason-CT (5B, native 3D) | — | **95.7%** (3/70 clean) | 1.9 | 1.1 |

Three structural reasons the gap exists:

1. **Closed-set vs open-set recall.** A 6-item checklist fixes the recall universe. A real report must find whatever is there — models missed ~1.4–1.9 actionable findings *outside* the checklist per scan while remaining "excellent" on it.
2. **Fabrication is invisible to AUC.** Yes/no tasks can't score hallucinated abnormalities; the full-report judge counted 0.9–2.1 false findings per scan.
3. **Specialist architecture ≠ generalist performance.** NVIDIA's native-3D model got the full 3D volume and scored *worse* than 2D-contact-sheet generalists (0/40 clean on out-of-distribution abdominal CTs). An independent AJR audit (Lo et al., PMID 43084268) found the same pattern in Stanford's Merlin foundation model: major actionable errors in **62% of full reports** (missed metastases, bowel perforation).

## Two more eval-design lessons from the same study

- **Scaling reasoning effort doesn't close capability gaps.** Low→High reasoning moved GPT-6.3 Astra from 11→13 clean reports out of 70; the other three frontier models **did not improve at all**. Effort scales compute, not perception.
- **Synthetic test data flatters every engine.** On 120 clean synthetic dictations, speech-to-text engines looked near-flawless (0.6–6.8 clinical errors/100 tokens). On 42 *real* de-identified radiologist dictations with natural pauses and self-corrections, clinical error rates jumped **10–20×** across all 7 engines (laterality swaps, negation flips, spinal-level and measurement errors). Real-world noise is the discriminator that synthetic benchmarks erase.

## Interpretation and limits

The author's counterintuitive conclusion: text-heavy medicine (histories, notes, differentials) is where frontier AI is genuinely strong today; autonomous image reporting is far off — narrow triage/workflow tools are the honest use case. Caveats he states himself: contact sheets aren't a full 3D PACS scroll with priors (explains some missed small lesions, not fabrications), automated judging isn't infallible, and per-track samples (30–120 scans) are moderate rather than multi-centre.

This is the medical imaging instance of a general evaluation pattern — see the analogous score-vs-reality gap in jailbreak evaluation cited under See also.

## See also

- [SoK: Understanding the Gap Between Jailbreak Evaluation Scores and Attack Effectiveness](explanation-sok-jailbreak-evaluation-score-effectiveness-gap.md)
- How to Select an LLM Benchmark Leaderboard for Your Use Case

## References

- [Are Radiologists Out of a Job? I Tested 8 AI Models to Find Out — RadAIBench (2026-12-15)](https://radaibench.org/articles/why-impressive-radiology-ai-scores-fall-apart-on-real-ct-reports/)
- [RadAIBench leaderboard](https://radaibench.org/#leaderboard)
- [Lo et al., American Journal of Roentgenology — Merlin full-report audit (PMID 43084268)](https://pubmed.ncbi.nlm.nih.gov/43084268/)
