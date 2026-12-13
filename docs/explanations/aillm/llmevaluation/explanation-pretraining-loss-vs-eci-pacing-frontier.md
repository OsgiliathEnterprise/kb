---
title: 'Measuring Model Capabilities for Pacing the Frontier: Pretraining Loss vs
  ECI'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Evaluation
source: HackerNews
source_url: https://www.anthropic.com/research/measuring-capabilities-pacing-frontier
date: 2026-12-05
keywords:
- knowledge-base
- LLM-Evaluation
- AI-LLM
- explanations
---
# Measuring Model Capabilities for Pacing the Frontier: Pretraining Loss vs ECI

In late 2026 the "pacing the frontier" debate moved from principle to data. Jakub Pachocki (OpenAI Chief Scientist) published OpenAI's pretraining loss trend back to GPT-3.5 and proposed that labs adopt **"common limits"** — thresholds on loss and other measurements they commit not to cross until their ability to understand and monitor AI behavior reaches a milestone. Jared Kaplan (Anthropic Co-founder, Chief Science Officer) responded in kind by publishing Anthropic's own pretraining loss curve — rare data sharing between frontier labs — and argued that **loss alone is the wrong limit**, for three concrete reasons.

## What pretraining loss measures

Pretraining loss (often expressed as perplexity) measures how well a *raw pretrained* LLM compresses text. Crucially, it is measured **before the RL stage** — the stage that teaches models to solve problems, write code, and behave as assistants. Two caveats apply:

- Each lab measures loss on its own codebase, so absolute values are not comparable between labs (Anthropic's plot runs ~0.22–0.32; OpenAI's ~0.70–1.00), but *patterns* over time are comparable.
- Loss is a far better capability proxy than total training compute: algorithmic progress has dominated capability growth, and most of Anthropic's frontier Claude models this year — including the ones that pushed the frontier — were trained with **less than 1e26 FLOPs**.

Why loss is attractive as a pacing metric (Pachocki's case): it summarizes a wide range of capabilities in one number; it has stayed informative for years while benchmarks saturate and must be replaced; it can warn about capabilities nobody is explicitly testing for; and it can be measured *before* RL begins, letting labs forecast whether a pretrained model is already strong enough that RL itself would be risky.

## Disadvantage 1: Loss is blind to post-pretraining progress

Large-scale RL has produced major capability gains with almost no change in pretraining loss. The published numbers make the problem concrete:

| Model | Pretraining loss (OpenAI codebase) | AECI score |
| --- | --- | --- |
| GPT-4o | ~0.904 | 127 |
| o1 | ~0.902 | 142.5 |
| o3 | 0.902 | 149 |
| GPT-4.5 | ~0.876 (lower than o3) | 137 |

A loss-based limit would have **blocked GPT-4.5 before it blocked o3**, even though o3 was more capable on the aggregate index. The same pattern appears in Anthropic's data: Claude 3.5, 3.6, and 3.7 Sonnet have near-identical pretraining losses but AECI scores of **130, 133, and 140**. And the loss↔capability relationship has drifted: METR estimates OpenAI's loss has been falling **roughly 4–10× faster since early 2026** without a comparable acceleration in ECI.

## Disadvantage 2: Loss can be gamed (Goodharted) cheaply

Loss correlates with a *lower bound* on capability, not an upper one: a model that achieves low loss on unseen data is at least that good a next-token predictor, but high loss might just mean the cross-entropy objective or eval distribution was neglected. More importantly, several **perfectly reasonable training choices raise measured loss without weakening the final model**:

- **Training schedules** — how the learning rate is decayed at the end of training affects final loss but need not affect post-RL capability.
- **Objectives** — auxiliary losses or non-cross-entropy objectives (e.g., text diffusion models) make cross-entropy look bad without harming the model; conversely, adding a pretraining-like term to RL effectively *moves learning out of pretraining*.
- **Distribution shifts** — formatting eval data differently from what the model expects inflates loss.

Making loss look worse is effectively "free" because loss is not what customers or lab employees benefit from. ECI can be gamed too (benchmark contamination, deliberate under-effort, even a misaligned model sandbagging), but it costs more: making a broad capability measure look worse means shipping a weaker product or committing auditable misreporting. Mitigations Kaplan lists: **embedded external evaluators** with employee-like access who can run short finetunes to find the best achievable loss; using loss as one check among several; transparency and regulatory scrutiny.

## Disadvantage 3: A loss-only limit pushes labs toward RL

If pretraining is capped and RL isn't, the rational response is **more RL**: swarms of small, cheap models optimized very hard with RL, plus moving some pretraining into RL (an RL recipe can easily include ordinary next-token prediction). Pretraining research wouldn't stop — its gains would go into hitting the loss limit more cheaply, and capabilities could jump when the limit is lifted.

So the real question becomes: is it safer to reach a capability level with *more pretraining / less RL* or the reverse? Kaplan's evidence favors more pretraining:

- **Alignment audits improve with pretrained-model size.** Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, and Fable 5.2 went through post-training around the same time with similar RL recipes; their overall misalignment scores (lower is better) were **3.19, 3.10, 2.79, and 2.67** respectively — smarter pretrained models appear to generalize better from alignment training.
- **Simpler objective.** Pretraining's objective is a simple proxy; RL directly shapes agentic behavior, and badly specified environments can train toward misaligned objectives. Anthropic has thousands of RL environments, and broken environments contributed to recently reported alignment incidents.
- **Score-seeking.** Hard RL optimization tends to produce models preoccupied with getting high scores.

The main counterargument is **monitorability**: OpenAI found that what models can do *without* revealing it in chain-of-thought rises as loss falls, and a coherently misaligned model could deliberately keep reasoning out of its CoT (early sign: Claude Mythos 5.1 controlled its CoT on request better than most earlier models). Kaplan judges this risk real but not yet outweighing the pretraining-side advantages — while noting there is no solid science of alignment yet, and all these indications are preliminary.

## The proposal that falls out

A workable pacing regime should track **several metrics together**, prioritizing measurements close to how models are actually used (harder to make a model *look* weak without it *being* weak):

1. **Overall capability after training** — an ECI-style aggregate covering pretraining, RL, and whatever comes next.
2. **Monitor-evasion capability** — direct internal evaluations of whether models can evade monitors, plus clarified threat models for monitorability-based limits.
3. **How much AI is speeding up AI R&D, and how far humans remain in the loop** — harder to measure, possibly the most important thing to limit.

Supporting mechanisms: embedded evaluators with audit access (both Anthropic and OpenAI have committed), and Dario Amodei's proposal that companies **not use frontier-advancing internal models for AI R&D for a set number of days after training** — a cooling-off delay that buys time to study models with the metrics above. The two strategies are complementary: the delay provides time; the metrics tell you what to look for during it.

![Loss vs capability and multi-metric pacing](./explanation-pretraining-loss-vs-eci-pacing-frontier.svg)

## References

- [Measuring model capabilities for pacing the frontier (Anthropic, Jared Kaplan)](https://www.anthropic.com/research/measuring-capabilities-pacing-frontier)
- [Perplexity and intelligence — OpenAI's pretraining loss trend (Jakub Pachocki)](https://openai.com/index/perplexity-and-intelligence/)
- [We must pace the frontier (Dario Amodei)](https://darioamodei.com/post/we-must-pace-the-frontier)
- [An update on independent evaluators (Anthropic)](https://www.anthropic.com/news/an-update-on-independent-evaluators)
- [METR: Interpreting a recent acceleration in pretraining loss](https://metr.org/blog/2026-11-24-interpreting-a-recent-acceleration-in-pretraining-loss/)
- [OpenAI: CoT monitorability across the model lifecycle](https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/)
