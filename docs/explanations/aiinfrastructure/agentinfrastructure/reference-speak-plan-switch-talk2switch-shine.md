---
title: 'Speak, Plan, Switch: A Benchmark and Interactive Agent Harness for Acting
  on Evolving User Intent'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Speak, Plan, Switch: A Benchmark and Interactive Agent Harness for
  Acting on Evolving User Intent (arXiv:2612.37610)'
source_url: https://arxiv.org/abs/2612.37610
date: '2026-12-23'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Speak, Plan, Switch: A Benchmark and Interactive Agent Harness for Acting on Evolving User Intent

## Overview

Talk2Switch is a benchmark for embodied agents that must switch goals during spoken interaction. The paper introduces two conditions—LIBERO-Goal-Switch without resets and Audio-Switch—and the SHINE harness for managing wording, planning, verification and recovery. It is a useful reference for agent-infrastructure designs where intent changes mid-task and the executor must not silently continue an obsolete plan.

## Problem Statement

Spoken interaction can revise the goal or add constraints while an agent is acting. A conventional pipeline may treat the new instruction as another utterance to transcribe, without updating the task state or verifying the revised plan. Talk2Switch separates success on the revised instruction from success on task management and dialogue responses.

## Key Contribution

- **LIBERO-Goal-Switch**: non-reset goal switching in embodied interaction.
- **Audio-Switch**: spoken interaction with switching requirements.
- Separate **instruction success rate (Instr SR)** and **interaction success rate (Inter SR)** metrics.
- **SHINE (Scene-memory Harness for Interaction and Non-reset Execution)**, a role-specific multi-agent harness with shared time-indexed scene memory and a VLA executor.
- An RSI-style feedback pipeline for improving demonstrations from failures.

## Technical Approach

SHINE assigns distinct prompts to wording, planning, verification and recovery agents. A shared, time-indexed scene memory lets those roles inspect the current interaction state, while the VLA executor performs the physical actions. Failure feedback is used to improve the demonstrations that guide the system.

## Reported Results

- Fine-tuning **π0.5** with SHINE gives a **+63.83 absolute percentage-point Instr SR** improvement on LIBERO-Goal-Switch relative to the original model.
- On Audio-Switch, the approach gives a **+41.19 absolute percentage-point Inter SR** improvement over an ASR-plus-agent baseline.
- The paper emphasizes that these are different metrics: instruction success measures the revised goal and constraints; interaction success covers task management and answers.

## Relevance to Our Domain

Relevant to agent infrastructure because it provides concrete benchmarks and metrics for mid-task intent changes, spoken interaction and recovery. Although the evaluation environment is robotics, the harness pattern—separate roles, shared state and explicit verification—transfers to other tool-using agents.

## References

- Paper: https://arxiv.org/abs/2612.37610
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37610