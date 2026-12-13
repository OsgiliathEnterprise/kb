---
title: 'Sleep-Time Training: From Deployment Experience to Persistent Agent Improvement'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Sleep-Time Training: From Deployment Experience to Persistent Agent
  Improvement (arXiv:2611.39784)'
source_url: https://arxiv.org/abs/2611.39784
date: 2026-12-01
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# Sleep-Time Training: From Deployment Experience to Persistent Agent Improvement

## Overview
Foundation agents are increasingly deployed as persistent personal assistants serving the same user across many sessions, yet their policies typically stay frozen after deployment. Corrections, latent preferences, and effective strategies discovered through interaction remain *external* to the policy — at best logged and retrieved reactively, or handled with extra inference-time compute — rather than internalized to shape future behavior proactively. Sleep-Time Training (STT) is a modality-agnostic, proactive deployment-time learning paradigm that consolidates daily interaction experience into persistent policy updates *before the user returns* — i.e., during idle "sleep" time.

## Problem Statement
The central obstacle: deployment trajectories collected during active sessions are **noisy and rarely successful**. Standard outcome-based reinforcement learning therefore has almost no effective learning signal to work with from real deployment traffic. STT is built specifically to overcome this sparse-signal problem.

## Key Contribution
- A proactive, modality-agnostic paradigm for turning raw deployment experience into durable policy improvement without adding online inference cost.
- A two-stage recipe that converts noisy, mostly-failing deployment trajectories into usable training signal:
  1. **Demonstration reconstruction** — an auxiliary model rebuilds environment-verified demonstrations from the noisy logs for supervised fine-tuning, recalibrating action priors toward viable execution paths.
  2. **Iterative step repair** — localizes the *earliest* defective intermediate step in a failed trajectory and constructs original→repaired trajectory pairs, supplying dense, off-policy contrast for group-relative reinforcement learning.
- **STT-Bench**, a controlled stateful testbed for continual adaptation across repeated sessions: a four-day benchmark with 20 multi-day base task families plus 20 held-out generalization families, under varying levels of preference disclosure.

## Technical Approach
Rather than discarding failed deployment runs, STT mines them. Stage (i) uses an auxiliary model to filter and reconstruct only the environment-verified parts into clean demonstrations for SFT — this fixes the action prior so the agent starts from viable paths. Stage (ii) then does fine-grained credit assignment: by finding the earliest defective step and pairing the original with a repaired version, it creates dense contrastive signal suitable for group-relative RL, sidestepping the need for successful end-to-end rollouts. Both stages run offline during idle time, so online serving latency is untouched.

## Results
Across three model scales and two architectures, STT significantly outperforms baselines **without increasing online inference cost**. Gains persist across consecutive sleep cycles (the improvements compound rather than wash out) and transfer to unseen workflows — evidence of genuine continual adaptation from deployment experience rather than benchmark overfitting.

## Relevance to Our Domain
This is a concrete answer to the "agents don't learn after deployment" problem that runs through our agent-training notes. The two-stage decomposition (reconstruct verified demos for SFT → earliest-step repair for dense RL contrast) is a reusable pattern for anyone trying to post-train an agent from messy production logs. STT-Bench's multi-day, preference-disclosure design is also a useful template for evaluating continual adaptation honestly.

## References
- Paper: https://arxiv.org/abs/2611.39784
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39784
- Related KB notes: experience-handoff RL for recursive self-improvement; online environment repair for coding agents
