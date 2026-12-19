---
title: acumen — Empirically Generating and Optimizing Package-Specific Agent Skills
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: arXiv
source_url: https://arxiv.org/abs/2612.27552
date: 2026-12-19
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# acumen: Optimizing Package-Specific Agentic Skills

## Overview
Badia-i-Mompel et al. (Dec 2026) test a plain assumption of the emerging "agent skills" ecosystem: do written skill instructions actually help coding agents use a library, and do agents even load them? Their framework, acumen, treats skill authoring as an empirical optimization loop — generate skills, measure task success / loading rate / cost across multiple agent models, and iteratively refine from failure feedback. Striking headline: naively generated skills gave **no significant improvement**, while optimized ones lifted held-out success from 54% to 93%.

## When to Use This
You maintain a library or internal platform and want coding agents (Claude, GPT-family via harnesses) to use it correctly — without fine-tuning. Also relevant to anyone shipping SKILL.md-style instruction packs who has never verified they help.

## Procedure (the acumen recipe)
1. **Curate a task suite** exercising realistic package usage; split into optimization, validation, and held-out test tasks.
2. **Generate a first skill** from the codebase (they used a single prompt over the repo). Measure baseline: task success without any skill.
3. **Measure three signals, not one**: task success, whether the agent *loads* the skill at all, and execution cost per run. Unoptimized skills often fail the loading test (45% mean loading rate in their study).
4. **Iterate on failures**: refine skill instructions using feedback from agent failure traces; optionally add wiki-style long-term memory across iterations.
5. **Select via validation tasks**, then evaluate the champion version on held-out test instances only.
6. **Ship it with the package** — the validated skill becomes distributable documentation.

## Verification / Results (on `decoupler`, an omics enrichment-analysis package)
- Skills generated with a single prompt, no optimization: no significant gain over the no-skill baseline.
- Skills optimized with Claude Fable 5.1: mean held-out success **54% → 93%**, mean skill-loading rate **45% → 85%**, improvements across all seven evaluated agent models from both providers, with no increase in mean cost per run.
- Optimization model matters enormously: the same pipeline optimized with GPT-6 Astra reached only 62% success / 56% loading.

## Notes & Pitfalls
- Agent-side adoption is a real bottleneck: a skill nobody loads cannot help; always instrument loading rate.
- Cross-model transfer was positive but the *optimizer* model's quality dominated outcomes — budget for a strong model in the optimization loop.
- The result generalizes beyond scientific Python: it is evidence that "documentation as prompt" must be validated like code, with train/validation/test discipline.

## References
- Paper: https://arxiv.org/abs/2612.27552
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27552?fields=title,citationCount,year
- Related: [[how-to-graceful-agent-timeouts]], [[explanation-evidence-driven-verification-skill]]
