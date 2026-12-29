---
title: Estimate ComfyUI Workflow Costs Before Running
diataxis: How-to Guide
domain: ai-machine-learning
topic: resource-optimization
source: sunsiyuan (DEV.to)
source_url: https://dev.to/sunsiyuan/what-a-comfyui-workflow-costs-before-you-run-it-jpo
date: '2026-12-29'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- how-to
---
# Estimate ComfyUI Workflow Costs Before Running

A workflow can combine free local nodes with partner nodes that bill Comfy credits on every run. Local GPU execution does not itself consume partner-node credits, while Comfy Cloud also spends credits on GPU time. Partner nodes show a price badge; if it is hidden, enable the pricing-badge setting. The article discloses that its author runs HaryAI, one of the providers discussed below.

Prices in the article are as of December 24, 2026, and ComfyUI prices can change.

## Diagram

![ComfyUI workflow cost calculation flow](howto-estimate-comfyui-workflow-costs.svg)

## 1. Read each node's billing unit

| Unit | Typical node | What to multiply by |
| --- | --- | --- |
| per run | video at a fixed length | number of nodes and queued runs |
| per second | some video models | seconds of output |
| per image | image nodes | images per run |
| per 1K characters | text to speech | length of the script |
| per 1K tokens | chat nodes | unknown until it runs |

The article uses **211 credits per US dollar**. Do not treat all badges as the same unit: a per-run price, a per-second price, and a token-based price require different inputs.

## 2. Calculate Seedance token cost

For Seedance 2.5 without a reference video, the article gives:

```text
tokens  = floor(width × height ÷ 1024 × (24 × seconds + 1))
credits = tokens ÷ 1000 × rate
```

The no-reference-video rates are 3.229 credits per 1K tokens at 480p and 720p, and 3.530 at 1080p. A direct script is:

```python
import math

CREDITS_PER_USD = 211
# Credits per 1K tokens for Seedance 2.5, no reference video
RATE = {"480p": 3.229, "720p": 3.229, "1080p": 3.530}
SIZE = {"480p": (854, 480), "720p": (1280, 720), "1080p": (1920, 1080)}


def seedance_credits(resolution, seconds):
    w, h = SIZE[resolution]
    tokens = math.floor(w * h / 1024 * (24 * seconds + 1))
    return tokens / 1000 * RATE[resolution]


for res in RATE:
    c = seedance_credits(res, 5)
    print(f"{res}, 5 s: {c:.0f} credits, ${c / CREDITS_PER_USD:.2f}")
```

Its sample output is:

```text
480p, 5 s: 156 credits, $0.74
720p, 5 s: 352 credits, $1.67
1080p, 5 s: 865 credits, $4.10
```

Cost grows with pixels; the article describes 1080p as about 2.5 times 720p. A connected reference video adds its seconds to the billed length at a lower rate. Because a badge cannot see that video's duration, it can show only a range.

## 3. Add up the whole workflow

For the article's example—four 2K keyframes with Nano Banana 3, four 8-second 720p Seedance animations, and a voiceover:

| Nodes | Credits | US dollars |
| --- | ---: | ---: |
| 4 × Nano Banana 3, 2K, minimal thinking | 61 | $0.29 |
| 4 × Seedance 2.5, 720p, 8 s | 2,243 | $10.63 |
| Total without the voiceover | 2,304 | $10.92 |

The voiceover is billed per 1K characters, so add it once the script length is known. The video dominates this example. Practical savings are to get keyframes right before animation, test motion at 480p before rendering keepers at 720p or 1080p, and bypass video nodes while working on earlier graph stages. The article notes that redoing an image costs cents while redoing an 8-second clip can cost $2.66.

For scale, the article says Comfy Cloud's $20 monthly plan includes 4,200 credits—about one full run of this graph and most of a second. Local ComfyUI can also use credits without a plan; check the actual account and node pricing rather than assuming a plan is required.

## 4. Use a workflow-file calculator cautiously

The article's browser calculator accepts a saved workflow or an API export, finds partner nodes, and evaluates price expressions from ComfyUI source. It reads the file in the browser without uploading it, skips muted and bypassed nodes, and lists custom nodes it does not know.

Its limits matter:

- Chat nodes billed by tokens are omitted from the total.
- A node can change a value such as duration at run time, changing the price.
- A custom node pack that calls a paid API is not necessarily priced.

Thus a calculated total is an estimate, not a guaranteed invoice.

## 5. Compare provider routes

The article reports that ComfyUI's price for the two discussed models is about 1.4 times the model maker's list price. Calling Google or BytePlus with your own keys from a custom node can instead use their list prices. It also reports a HaryAI route for the same eight image and video nodes at $7.14 instead of $10.92, using Seedance 2.5 Unlock. These are provider-specific comparisons, not universal prices; the author's HaryAI disclosure applies.

## References

- [DEV.to: What a ComfyUI workflow costs before you run it](https://dev.to/sunsiyuan/what-a-comfyui-workflow-costs-before-you-run-it-jpo)
- [ComfyUI partner-node pricing](https://docs.comfy.org/tutorials/partner-nodes/pricing)
- [ComfyUI settings: partner-node pricing badge](https://docs.comfy.org/interface/settings/comfy#show-partner-node-pricing-badge)
- [HaryAI ComfyUI cost calculator](https://haryai.com/en/comfyui-cost-calculator?utm_source=devto)
