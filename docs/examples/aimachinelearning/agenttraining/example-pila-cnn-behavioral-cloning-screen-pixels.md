---
title: 'PILA: Behavior-Cloning a 136k-Parameter CNN to Drive a Browser Game from Screen
  Pixels Alone'
diataxis: Example
domain: ai-machine-learning
topic: agent-training
source: DEV.to Tech News
source_url: https://dev.to/tryfonaskam/pila-teaching-a-136k-parameter-cnn-to-drive-polytrack-by-watching-me-play-18gb
date: 2026-12-13
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- examples
---
# PILA: Behavior-Cloning a 136k-Parameter CNN from Screen Pixels

A minimal, complete **imitation-learning (behavior cloning)** pipeline: the agent learns to drive the browser racing game *PolyTrack* purely by watching the author play — **no game API, no reward function, no hand-written driving rules**. Screen pixels in, keyboard + mouse out. Apache-2.0: [tryfonaskam/pila](https://github.com/tryfonaskam/pila).

## The four-script pipeline

| Script | Role |
|---|---|
| `loop_datamaker.py` | Records synchronized screen frames + human inputs while the author drives (the demonstration dataset) |
| `train.py` | Trains a small CNN (135,913 parameters, ~0.5 MB) on the **last 4 frames** (stacked: `12×256×256` RGB) to predict **nine control values** |
| `play.py` | Captures live frames with `dxcam`, runs the model at up to 120 FPS, injects predicted inputs into the game |
| `cluster.py` | Runs KMeans + PCA over CNN features to visualize which gameplay states the network treats as similar |

Key design points worth copying for any pixels→actions cloning project:

- **Frame stacking instead of recurrence**: 4 consecutive frames (12 channels) give motion cues without an RNN — at 30 FPS that is ~0.13 s of context.
- **Tiny model is enough for reactive steering** (~0.5 MB) *when the window size and driving style stay consistent* — the policy is tightly coupled to the capture resolution and distribution.
- **Fast record → train → play loop** allows a full iteration in an afternoon, which matters more for hobby-scale IL than model size.

## Honest limitations (the instructive part)

- **No validation split** — training loss cannot separate *learned driving* from *memorized frames*; loss curves are nearly meaningless as evidence of generalization.
- **0.13 s context window** (4 frames @ 30 FPS) is thin for anticipating corners — the policy can only react, not plan.
- **Global pooling discards spatial layout**, weakening steering precision that depends on *where* features fire.
- Mouse output head is off by default; capture is locked to the training resolution.
- No evaluation harness exists yet — the author is explicitly asking for one (open contribution point).

## Takeaway

Behavior cloning from raw pixels does not need a large model: a 136k-parameter CNN suffices for a reactive, narrow-distribution policy. The hard problems are all in **data and evaluation**, not capacity: distribution coupling (resolution/style), context length, and the absence of a held-out set that distinguishes recall from skill. `cluster.py`'s KMeans/PCA over CNN features is a cheap, reusable trick for sanity-checking whether the representation groups gameplay states sensibly.

## References

- [PILA: teaching a 136k-parameter CNN to drive PolyTrack by watching me play — DEV.to](https://dev.to/tryfonaskam/pila-teaching-a-136k-parameter-cnn-to-drive-polytrack-by-watching-me-play-18gb)
- [tryfonaskam/pila — GitHub (Apache-2.0)](https://github.com/tryfonaskam/pila)
- [dxcam — fast DirectX screen capture for Python](https://github.com/ra1nty/DXcam)
