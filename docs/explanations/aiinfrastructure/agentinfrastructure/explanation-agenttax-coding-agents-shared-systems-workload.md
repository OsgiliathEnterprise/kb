---
title: 'AgentTax: AI Coding Agents as an Emerged Systems Workload on Shared Infrastructure'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: AgentTax: Understanding AI Coding Agents as an Emerged Systems Workload
  (arXiv:2612.22614)'
source_url: https://arxiv.org/abs/2612.22614
date: '2026-12-15'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# AgentTax: AI Coding Agents as an Emerged Systems Workload

*Bintang Dwi Marthen, Yunjia Zheng, Yiyu Liu, Raminder Singh, Manasvita Joshi, Minlan Yu, Juncheng Yang. arXiv:2612.22614 (cs.DC), submitted 2026-12-14.*

## Overview
This paper reframes AI coding agents as *system users*: when an agent turns a goal into shell commands, file edits, and job submissions, it behaves like a human operator working at several hundred times human speed — on infrastructure that was dimensioned for humans. The authors coin the term **agent tax** for the extra load an agent imposes on a shared system beyond what its actual task requires, and quantify it with an unusually strong empirical basis: 26 days of eBPF traces from all eight login nodes of a production HPC cluster, joined with Slurm accounting records.

## Problem Statement
Shared systems (login nodes, schedulers, shared storage) assume a human cadence: sessions are idle most of the time, scheduler polls are rare, directory scans are occasional. Agents break every one of these assumptions. The open question the paper answers is *how much* and *where* — which shared components absorb the surplus load, and whether the behavior is incidental or intrinsic to how agents work.

## Key Contribution
- A measurement-backed definition of the "agent tax" and the first end-to-end quantification on a real production cluster (26 days, 8 login nodes, 2.05M agent tool calls to be released as an anonymized dataset).
- Headline exposure figures: 33% of login-node users ran agents during the window, and agent-submitted jobs consumed 41% of cluster GPU-hours.
- Per active user-day, agents query the scheduler **18×** more often than humans and scan shared storage **41×** more often — the two dominant tax channels.
- A design sketch for the other side of the interface: since agents react immediately to messages, a *scheduler agent* can negotiate job size with the user's agent and return approved, actionable fixes when it refuses a submission.

## Technical Approach
The method is systems forensics: eBPF probes on every login node capture syscalls, process activity, and I/O; Slurm accounting provides the job-side view; the two are joined per user-day to separate what the task *required* from what the agent *additionally generated*. The tax decomposes into recognizable patterns: idle agent sessions pinning DRAM on shared hosts, tight polling loops against the scheduler, repeated recursive scans of shared filesystems, over-resourced job requests, and re-execution of steps whose failures were already diagnosed. Crucially, the authors argue these patterns follow from agent architecture (probe-poll-retry loops with no memory of system cost), so they will recur on any shared system agents touch — CI farms, Kubernetes clusters, internal clouds.

## Results
- Agents add load to *every* shared component, dominated by operations that were cheap at human pace.
- The negotiation experiment suggests machine-speed request/response makes policy dialogue feasible: a scheduler agent can right-size jobs and return fixes that the rule owner pre-approved.
- The 2.05M-tool-call dataset is the reusable artifact: it is the first large trace corpus of agent-on-shared-systems behavior.

## Relevance to Our Domain
For anyone operating agent infrastructure, this is the capacity-planning wake-up call: agent traffic is not human traffic scaled up, it is a *different workload class* with pathological access patterns for schedulers, NFS-style storage, and session-based resources. The findings map directly onto our notes on agent sandboxing and orchestration — the same poll-and-scan loops that tax an HPC cluster will tax a Kubernetes API server or a shared CI runner pool. The negotiation idea (agents as first-class counterparties in resource allocation) is a concrete pattern worth tracking for cluster gateway design.

## References
- Paper: https://arxiv.org/abs/2612.22614
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22614 (not yet indexed at time of writing — paper is &lt;24h old)
- Related KB notes: AgentChaos chaos-engineering how-to, agent sandbox/trace-diagnostics notes in the same topic directory
