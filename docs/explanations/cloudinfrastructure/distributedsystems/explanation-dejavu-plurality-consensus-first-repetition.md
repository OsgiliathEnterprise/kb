---
title: 'DéjàVu: Plurality Consensus by First Repetition'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: DéjàVu: Plurality Consensus by First Repetition (arXiv:2611.34534)'
source_url: https://arxiv.org/abs/2611.34534
date: 2026-11-25
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# DéjàVu: Plurality Consensus by First Repetition

**Authors:** Niccolò D'Archivio (COATI, Inria, CNRS, I3S, Université Côte d'Azur), George Giakkoupis (Inria, Univ Rennes, CNRS, IRISA), Frédéric Giroire (COATI, Inria, CNRS, I3S, Université Côte d'Azur), Emanuele Natale (COATI, Inria, CNRS, I3S, Université Côte d'Azur)

## Overview
DéjàVu (arXiv:2611.34534) is a strikingly minimal protocol for *plurality consensus* — getting a population of agents to agree on the initially most-popular opinion. In each synchronous round an agent samples one uniformly random peer and adopts the first opinion it sees **twice**, then wipes its memory. No counters, no population size, no knowledge of how many opinions exist — just repetition detection, a capability the authors note exists even in single neurons and mirrors the psychological mere-exposure effect.

## Problem Statement
Classical opinion-dynamics protocols (e.g. $h$-majority) require agents to count sampled opinions or know parameters of the population. The question: how much coordination machinery is actually necessary to converge on the plurality opinion, and how does a purely memory-based adoption rule compare?

## Key Contribution
- A protocol whose only primitive is "adopt the first opinion observed twice, then reset memory."
- A high-probability convergence bound: with $n$ agents, $k$ initial opinions, plurality count $M_0$ and bias $\Delta_0$, if $\Delta_0 = \Omega(\sqrt&#123;M_0 \log n&#125;)$ then consensus on the plurality is reached in $O(\sqrt&#123;n/M_0&#125;\,\log(eM_0/\Delta_0) + \log\log n)$ rounds.
- A comparison result: in that bias regime DéjàVu is asymptotically never slower than $h$-majority collecting its $h$ samples one per round, for any fixed (even per-configuration-optimal) $h$ — and for some initial configurations it is asymptotically faster for every $h$.
- A technical novelty: opinion counts alone don't determine the dynamics, because each adoption depends on a hidden memory accumulated across rounds while the population changed. The authors derive the exact law of memories conditioned on the opinion/reset history and track how the plurality's advantage is distributed across *memory ages*, weighting recently-reset agents more (they are less likely to reset again soon).

## Technical Approach
The analysis treats agent memory as a hidden state coupled to the opinion process: agents with older, fuller memories reset sooner, so an advantage concentrated in "old" agents can evaporate. The proof machinery conditions the memory distribution on the observable history and follows the plurality margin through memory-age classes — one of the few rigorous multi-opinion convergence results of this kind (prior rigorous results cover only two opinions).

## Technical deep-dive (verified against the full paper, added 2026-11-30)

**Model.** The classical uniform $\mathcal&#123;PULL&#125;$ model (pull anti-entropy / "random phone calls", Demers et al. 1987; Karp et al. 2000): synchronous rounds, each agent samples one independent uniformly random peer — possibly itself — and rounds count messages per agent. DéjàVu starts from empty memories; every adoption, including a self-adoption, resets the memory. The paper is purely theoretical — no experiments or testbed.

**Theorem 1 (precise statement).** With $2 \le k \le n$ agents and sufficiently large $n$, if the bias condition $\Delta_0 \ge L_c\sqrt&#123;M_0 \log n&#125;$ holds for a sufficiently large constant $L_c$, then w.h.p. (probability $\ge 1 - n^&#123;-c&#125;$ for arbitrary fixed $c > 0$) the initial leader reaches *absorbing* consensus within $O(\sqrt&#123;n/M_0&#125;\,\log(eM_0/\Delta_0) + \log\log n)$ rounds; in particular $O(\sqrt&#123;k&#125;\,\log(e/\varepsilon_0) + \log\log n)$ where $\varepsilon_0 = \Delta_0/M_0$ is the relative bias.

**Why the bound has that shape (the paper's own heuristic).** An agent with $a$ observations since its last reset adopts an opinion of density $q$ in the next round with probability $\approx a\,q^2$ — so adoptions favor each opinion in proportion to the *square* of its density. The leader gains about $n p_0^2 t^2/2$ new holders within $t$ rounds and reaches "as many as it has" by $t \approx 1/\sqrt&#123;p_0&#125;$, long before a typical agent first sees the leader twice ($\approx 1/p_0$ rounds). Each window of $\approx 1/\sqrt&#123;p_0&#125;$ rounds multiplies the relative bias by a constant factor; after $O(\log(e/\varepsilon_0))$ windows the relative bias is constant, and the last dissenters' fraction roughly *squares every four rounds*, giving the additive $\log\log n$ cleanup. The bias condition exists because the initial gap must exceed the random fluctuations of the gap over the first window, which are of order $\sqrt&#123;M_0 \log n&#125;$.

**Comparison with streaming $h$-Majority.**
- *Proposition 2* (new lower bound; holds from **every** non-consensus configuration — no balance or positive-bias assumption): $T_&#123;\mathsf&#123;HM&#125;&#125;(h) = \Omega\bigl(h + \min\&#123;n/(hM_0),\, \sqrt&#123;n/\log n&#125;\&#125;\bigr)$ for every fixed $h \ge 1$; and if $M_0 = o(n)$ with $M_0 \ge \log n \log\log n$, then $T_&#123;\mathsf&#123;HM&#125;&#125;(h) = \Omega\bigl(\sqrt&#123;n/M_0&#125;\,\log\log(n/M_0)\bigr)$.
- *Theorem 3* (constant-factor comparison): in the bias regime of Theorem 1, for every fixed $h$ — even one chosen using the entire initial configuration — $T_&#123;\mathsf&#123;HM&#125;&#125;(h) = \Omega(\sqrt&#123;n/M_0&#125;)$ and $T_&#123;\mathsf&#123;DV&#125;&#125; = O(T_&#123;\mathsf&#123;HM&#125;&#125;(h))$, and the statement holds for every coupling of the two executions, including independent ones.
- *Corollary 4* (strict separation): in the regime $\log n \log\log n \le M_0 \le n/(\log\log n)^2$ with $\varepsilon_0 \ge \varepsilon_&#123;\min&#125;$, $T_&#123;\mathsf&#123;DV&#125;&#125; = O(\sqrt&#123;n/M_0&#125;)$ while $T_&#123;\mathsf&#123;HM&#125;&#125;(h) = \Omega(\bigl(\sqrt&#123;n/M_0&#125;\,\log\log(n/M_0)\bigr))$ for every fixed $h$. The advantage is at least $\Omega(\sqrt&#123;\log\log(n/M_0)&#125;)$ even against an optimally chosen fixed sample size, and $\Omega(\log\log(n/M_0))$ at the balanced tuning $h = \Theta(\sqrt&#123;n/M_0&#125;)$.

**Why DéjàVu can be faster.** Streaming $h$-Majority collects the same fixed $h$ samples before every update even as the configuration changes. In DéjàVu a repetition arrives sooner when the leader is larger — the protocol *automatically adjusts its update frequency* without knowing $n$, $M_0$, or $k$, and without counting samples. Per-agent memory is a set of at most $k$ opinions (no counters), and the per-agent memory budgets of the two protocols are comparable (paper §6).

**Lineage and context.** DéjàVu was introduced in earlier work by d'Amore, D'Archivio, Giakkoupis, Giroire & Natale (PODC 2026 brief announcement; arXiv:2604.03648), which analyzed variants keeping *no* memory across rounds (a capped variant in $\mathcal&#123;PULL&#125;(h)$, and a sample-within-a-round-until-repetition variant); those needed the parameter $h \approx \sqrt&#123;n/M_0&#125;$ and carried a $\log n$ factor. The present paper's persistent-memory version needs no parameter and replaces $\log n$ by $\log(e/\varepsilon_0) + \log\log n$. Concurrent independent work (d'Amore, Rybicki, Shimizu, Shiraga & Vacus, arXiv:2610.40562) proves lower bounds for every memoryless opinion-symmetric rule in $\mathcal&#123;PULL&#125;(h)$ that outputs one of its inputs. The single-agent rule has a classical statistical counterpart: Cacoullos–Sobel inverse sampling with stopping number two (Bechhofer–Elmaghraby–Morse, 1959) for selecting the most probable multinomial cell.

## Relevance to Our Domain
Population-protocol theory underpins practical gossip-based coordination, eventually-agreement heuristics, and lightweight leader/decision propagation in large fleets (service discovery, config convergence, cache invalidation broadcasts). DéjàVu shows a surprisingly weak primitive — "remember until you see it twice" — suffices for plurality decisions, which is a useful design point when agent state must stay near-zero.

## References
- Paper: https://arxiv.org/abs/2611.34534 (full text: https://arxiv.org/html/2611.34534v1, CC BY 4.0; v1 submitted 25 Nov 2026)
- Prior work on DéjàVu (PODC 2026 brief announcement + full version): https://arxiv.org/abs/2604.03648
- Concurrent h-Majority lower bounds (d'Amore, Rybicki, Shimizu, Shiraga & Vacus): https://arxiv.org/abs/2610.40562
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.34534
