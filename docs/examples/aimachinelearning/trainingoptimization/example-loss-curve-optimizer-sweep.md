---
title: 'Debugging a Stuck Loss Curve: SGD vs Momentum vs Adam Sweep'
diataxis: Example
domain: ai-machine-learning
topic: training-optimization
source: DEV.to Tech News
source_url: https://dev.to/aheadmintofficial/my-loss-curve-wouldnt-go-down-a-debugging-checklist-for-learning-rate-momentum-and-adam-1jib
date: 2026-12-10
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- examples
---
# Debugging a Stuck Loss Curve: SGD vs Momentum vs Adam Sweep

A minimal, runnable triage kit for the three optimizer causes of a stuck, oscillating, or NaN loss curve (before blaming architecture). Shape-of-curve diagnosis, then a 200-step comparison sweep.

## Read the shape of the curve first

| Curve shape | Likely cause |
|---|---|
| Flat from the start | LR too small, **or gradients never reach weights** (frozen layers, detached tensor, forgotten `optimizer.step()`) |
| Wild zig-zag or `nan` | LR too large — each update overshoots the minimum |
| Drops fast, then plateaus high | Flat region; momentum or an adaptive optimizer helps |
| Train loss falls, val loss rises | Not an optimizer problem — overfitting |

## The sweep (runs in seconds, CPU)

```python
import torch, torch.nn as nn

torch.manual_seed(0)
X = torch.randn(512, 10)
y = X @ torch.randn(10, 1) + 0.1 * torch.randn(512, 1)

def run(make_opt):
    model = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 1))
    opt = make_opt(model.parameters())
    for _ in range(200):
        opt.zero_grad()
        loss = nn.functional.mse_loss(model(X), y)
        loss.backward()
        opt.step()
    return loss.item()

for name, mk in {
    "SGD lr=1e-4":        lambda p: torch.optim.SGD(p, lr=1e-4),
    "SGD lr=1e-2":        lambda p: torch.optim.SGD(p, lr=1e-2),
    "SGD+momentum 0.9":   lambda p: torch.optim.SGD(p, lr=1e-2, momentum=0.9),
    "Adam lr=1e-3":       lambda p: torch.optim.Adam(p, lr=1e-3),
}.items():
    print(f"{name:18s} final loss = {run(mk):.4f}")
```

Typical result: tiny-LR SGD barely moves; momentum at the same LR is noticeably faster; Adam at 1e-3 lands sensibly with no tuning.

## Why momentum and Adam differ

- **SGD** steps along the current gradient only.
- **Momentum** keeps a velocity: consistent directions accumulate speed, noisy back-and-forth directions cancel.
- **Adam** tracks per-parameter averages of the gradient *and* the squared gradient, so every weight gets an effective per-parameter step size — forgiving by default; well-tuned SGD+momentum still tends to generalize better.

## When the curve goes NaN: gradient clipping

If the zig-zag escalates to `inf`/`nan`, gradients are exploding between steps — clip them right after `backward()` and before `step()`:

```python
loss.backward()
torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)  # rescales the
                                                                    # whole grad vector if ‖g‖ > max_norm
opt.step()
```

`clip_grad_norm_` preserves gradient *direction* (scales to `max_norm` only when the norm exceeds it); `clip_grad_value_` clamps each element instead and distorts direction — prefer norm-clipping. `max_norm=1.0` is the common default; RNN/transformer training often uses 0.5–5. Clipping masks symptoms though: persistent clipping usually means LR is still too high or the loss scale/init is off — fix the cause first.

## The checklist (ordered — do not skip ahead)

1. **Confirm loss can go down at all: overfit a batch of 10 examples to ~0.** If it can't, the bug is plumbing, not hyperparameters.
2. Sweep the learning rate **across powers of ten** (1e-4, 1e-3, 1e-2…).
3. On SGD, add **momentum 0.9**.
4. Baseline **Adam at 1e-3**.
5. *Only then* start changing the model.

## Caveats

- The source post links to a vendor article for background; the sweep and checklist above stand on their own.
- For LLM-scale training the same triage order applies but step 2 becomes LR-range tests / scaling-law-informed sweeps (see the TIPSweep tutorial in this folder); AdamW and warmup replace plain Adam.

## References

- **DEV.to — My Loss Curve Wouldn't Go Down: A Debugging Checklist for Learning Rate, Momentum and Adam** (aheadmint, 2026-12-09): [https://dev.to/aheadmintofficial/my-loss-curve-wouldnt-go-down-a-debugging-checklist-for-learning-rate-momentum-and-adam-1jib](https://dev.to/aheadmintofficial/my-loss-curve-wouldnt-go-down-a-debugging-checklist-for-learning-rate-momentum-and-adam-1jib)
- Related in this KB: `tutorial-tipsweep-learning-rate-transfer.md`, `explanation-muon-complexity-separation-sgd.md`, `explanation-halfbit-optimizer-state-fault-tolerance.md`
- [Gradient clipping in PyTorch (GeeksforGeeks)](https://www.geeksforgeeks.org/deep-learning/gradient-clipping-in-pytorch-methods-implementation-and-best-practices/) — clip_grad_norm_ vs clip_grad_value_, best practices
