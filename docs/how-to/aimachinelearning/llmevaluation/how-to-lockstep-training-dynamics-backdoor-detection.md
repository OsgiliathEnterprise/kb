---
title: 'LockStep: Detecting Low-Rate Backdoor Poisoning in Code Models from Training
  Dynamics'
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: LockStep: Detecting Low-Rate Backdoor Poisoning in Code Models from
  Training Dynamics (arXiv:2612.25530)'
source_url: https://arxiv.org/abs/2612.25530
date: 2026-12-18
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# LockStep: Detecting Low-Rate Backdoor Poisoning in Code Models from Training Dynamics

## Objective

Detect backdoored checkpoints of code-generation models **before deployment**, when the poisoning rate is too low (2%) for existing defenses to catch. LockStep turns the training trajectory into a security signal: it monitors the loss of a small held-out "trigger-aware sentinel set" during fine-tuning and flags runs whose sentinel behavior deviates from clean training.

## Background: Why Existing Defenses Fail Here

Code models are attractive backdoor targets because trigger syntax (comment prefixes, identifier tokens, formatting patterns) is natural and low-noise. The state-of-the-art pre-training defense for this setting, **KillBadCode**, needs a poisoning rate above **15%** to detect. The authors validate this gap on three architectures (StarCoderBase-1B, StarCoder2-3B, DeepSeek-Coder-1.3B) at 2/5/10/15% rates and four trigger types — below 15%, KillBadCode misses. Meanwhile post-training methods (SLLP, CLP) barely dent attack success rates.

## Procedure

1. **Build sentinel sets.** Construct **150 clean code samples** paired with **50 trigger-appended variants** of the same clean inputs. These never participate in training.
2. **Instrument fine-tuning.** At each epoch, record the **mean loss over trigger-appended sentinels**.
3. **Track the deviation metric.** Compute **Mean Deviation (MD)** — how far the trigger-sentinel loss trajectory strays from the pattern of clean training. Backdoor injection imprints a characteristic anomaly: the model's loss on trigger-augmented inputs diverges from the clean baseline even when benign validation loss looks perfect.
4. **Gate deployment.** Flag runs whose MD trajectory exceeds the clean-training envelope. LockStep reaches **average ROC-AUC 1.000** at 2% poisoning — perfect separation at a rate four times below KillBadCode's floor.
5. **Keep the cost budget.** The whole probe adds **&lt; 3%** fine-tuning time (250 sentinel evaluations per epoch is negligible against full-data passes).

## Evidence (What the Detection Leaves Intact)

- Clean utility preserved: pass@1 and BLEU within **0.6%** and **0.4%** of original checkpoints.
- Backdoors remain active when undetected: attack success rates **86.7–100%** across architectures and triggers — confirming the threat is real, not theoretical.
- Post-training mitigations (SLLP/CLP) are insufficient: ASR stays **46.6–100%**.

## Interpretation & Limits

- The signal is dynamic, not static: unlike weight-norm or activation-spectral detectors, LockStep needs access to the fine-tuning loop. This makes it a **supply-chain control for organizations that fine-tune in-house** (or that can demand training telemetry from model vendors), not a black-box scanner for arbitrary third-party checkpoints.
- Evaluated on 1–3B coder models and comment/identifier/formatter-style triggers; generalize cautiously to larger models and semantic triggers.

## Relevance to Our Domain

Fits our MLOps/model-provenance security line (client-side backdoor defense limits, model provenance auditing). Practical takeaway for training pipelines: attach a sentinel set to every fine-tuning job and log the trigger-loss deviation metric — it's a ~3% overhead gate that catches low-rate poisoning that all weight-level methods miss.

## References

- Paper: https://arxiv.org/abs/2612.25530
- Code: https://github.com/khanhdoduyhai/LockStep
- Related: KillBadCode (pre-training SOTA for code-model backdoor defense)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25530
