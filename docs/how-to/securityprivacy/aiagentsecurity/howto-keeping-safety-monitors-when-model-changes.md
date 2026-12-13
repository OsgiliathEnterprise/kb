---
title: Keeping Safety Monitors When the Model Changes
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Keeping Safety Monitors When the Model Changes (arXiv:2612.11554)'
source_url: https://arxiv.org/abs/2612.11554
date: 2026-12-08
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Keeping Safety Monitors When the Model Changes

## Overview

Linear detectors fitted on an LLM's activations are a cheap runtime guard: they can scan every reply for harmful content, prompt-injection attempts, or persona drift, and can even fire before the model finishes generating. Their catch is brittleness — each detector is tied to the exact model it was trained on, so every model upgrade forces a full retraining campaign. This paper shows you can instead *translate* existing detectors to the new model with a small unlabeled corpus, retaining nearly all detection quality.

## When to Use This

You run activation-based safety monitors for several behaviours (harmfulness, injection, persona drift…), you upgrade models frequently (new release, larger size, new family), and your labelled safety corpora are private, licensed, or simply unavailable for the new checkpoint.

## Procedure

1. **Inventory your detectors.** List every behaviour you monitor and keep, for each, the fitted linear detector from the old model M₀ plus the labelled set it was trained on (even if you cannot re-share it).
2. **Collect a small unlabeled bridge corpus.** Gather a few hundred ordinary user chats run through *both* the old model M₀ and the new model M₁. No labels are needed — this is the key cost saving.
3. **Fit an activation translator.** Learn a ridge regression mapping M₀ activations to M₁ activations on the bridge corpus. One translator serves all detectors.
4. **Compose detectors.** For each old linear detector, push it through the translator to obtain its M₁ equivalent — no re-extraction of labelled activations, no retraining pipeline.
5. **Refit where labels exist.** For any behaviour where you *do* have labelled texts on the new model, refit the moved detector on them: the paper finds this beats training a detector from scratch on the same labelled data.
6. **Validate against a retrained baseline.** Compare moved-detector AUROC to a detector retrained on full labelled data; the paper's moved detectors land within ~0.02 AUROC on average.
7. **Spot-check cross-lingual behaviour.** The authors verified detectors trained only on English still detect in seven other languages and keep that ability after translation — but sample each language you actually serve.

## Cost Model

One translator costs roughly the same as retraining five detectors from scratch. With N monitored behaviours, translation pays off at N ≳ 5 — typical for production safety stacks.

## Key Results (from the paper)

- Eight models across five families, seven monitored behaviours: moved detectors within ~0.02 AUROC of fully retrained ones.
- Refitting a moved detector on new-model labels outperforms training from scratch on those same labels.
- English-only-trained detectors transfer across eight languages before and after translation.

## Caveats

- Ridge translation assumes representational alignment between the two models; the study covers same-lineage-style upgrades (new release, larger size, five families) — treat a wholesale architecture change as unvalidated until step 6 passes.
- A monitor that silently degrades is worse than one you retire: gate every model swap on the AUROC comparison, not on a spot check.

## Relevance to Our Domain

Our agent-security coverage already treats activation monitors as a runtime layer; this closes the operational gap — model churn is exactly when guards quietly disappear because "we'll retrain later." Bake the translator step into the model-upgrade runbook so safety coverage survives the swap.

## References

- Paper: https://arxiv.org/abs/2612.11554 — Chacón Menke, Galván-López (arXiv, Dec 2026)
- Related: [[how-to-keep-safety-monitors-when-model-changes]] see also the backdoor-persistence note in model-provenance for why monitors remain necessary post-fine-tune.
