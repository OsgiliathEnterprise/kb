---
title: 'From One Bit to Logarithmic Messages: Efficient Computation in Anonymous Dynamic
  Networks'
diataxis: Explanation
domain: system-design
topic: distributed-systems-foundations
source: arXiv (2612.40541)
source_url: https://arxiv.org/abs/2612.40541
date: 2026-12-24
keywords:
- knowledge-base
- distributed-systems-foundations
- system-design
- explanations
---
# From One Bit to Logarithmic Messages: Efficient Computation in Anonymous Dynamic Networks

## Overview
The paper studies deterministic computation by n anonymous agents communicating in synchronous rounds over a network whose links may change arbitrarily from round to round. Each agent broadcasts one message to its current neighbors, and some agents are marked as leaders with a known total number of leaders.

## Problem Statement
The agents initially know no bound on the total number n and learn their degree only after sending in a round. The question is how exact computation and simultaneous halting can be achieved with very small messages despite anonymity and dynamic connectivity.

## Key Contribution
- With one-bit messages on connected simple graphs, agents can compute n exactly and halt simultaneously within **O(n^3 log n)** rounds.
- A main procedure uses O(n^3) rounds and logarithmic working memory to produce a common upper estimate U satisfying **n ≤ U &lt; 8n**.
- Extension to every computable function of the multiset of inputs within **O(n^3 log n + n^2 B)** rounds for inputs of at most B bits.
- Additional results for messages and inputs of O(log n) bits, including exact input frequencies without leaders and multiset computation with leaders.

## Technical Approach
The construction first establishes a shared approximate bound on network size, then supports exact computation and termination. The paper also analyzes how leader knowledge and degree timing affect message and round complexity.

## Results
- Without leaders, agents that know an upper bound D on the time needed to broadcast a message to the whole network can compute exact input frequencies in **O(nD)** rounds.
- With leaders, agents can compute the multiset of inputs in **O(n^3)** rounds, or **O(n^2)** rounds if they learn their degree before sending in each round.

## Relevance to Our Domain
This is a distributed-systems foundations note about anonymous computation, dynamic graphs, and message complexity. It is useful for reasoning about algorithms that cannot rely on stable identities or a fixed network topology.

## References
- Paper: https://arxiv.org/abs/2612.40541
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40541?fields=title,citationCount,year (citation count unavailable after HTTP 403)
