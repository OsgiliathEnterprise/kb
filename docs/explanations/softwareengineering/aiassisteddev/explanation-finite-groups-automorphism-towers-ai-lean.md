---
title: Finite Groups have no Nontrivial Periodic Automorphism Towers
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Finite Groups have no Nontrivial Periodic Automorphism Towers (arXiv:2612.41408)'
source_url: https://arxiv.org/abs/2612.41408
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Finite Groups have no Nontrivial Periodic Automorphism Towers

## Overview

The paper proves that, up to isomorphism, the iterated automorphism tower of a finite group cannot be periodic unless it is already constant. It also reports that a system of AI agents found the argument and produced a complete formal proof in Lean.

## Problem statement

The result answers a question of Simon Thomas in the negative. If the `n`-fold iterated automorphism group `Aut^n(G)` is isomorphic to `G` for some `n ≥ 1`, then `Aut(G)` is already isomorphic to `G`. Thus a nontrivial periodic tower cannot occur.

## Technical approach

The proof reduces the problem to finite `p`-groups and uses two invariants:

- For a finite nonabelian `p`-group `P`, the elementary abelian rank satisfies `a(P) ≤ a(Aut P)`.
- When `Aut P` is itself a `p`-group and the rank does not grow, a measure of the distance from having a normal elementary abelian subgroup of largest order strictly decreases unless that distance is already zero.

In a periodic tower these quantities must remain constant, leaving a short analysis of the remaining `p`-group cases.

## Results and verification

The paper reports the theorem and a Lean 4 formal proof linked in an appendix; the arXiv comment describes the paper as 16 pages. It does not present a coding-agent benchmark or comparative performance measurement. The relevant engineering lesson is the combination of agent-generated mathematical search with machine-checked verification.

## Related work

- Simon Thomas, *The automorphism tower problem*, [manuscript](https://sites.math.rutgers.edu/~sthomas/tower.pdf): the problem setting behind the result.
- Simon Thomas, *Periodic automorphism towers*, [MathOverflow question 27861](https://mathoverflow.net/questions/27861) (2010): the periodic-tower question answered here.
- H. Wielandt, *Eine Verallgemeinerung der invarianten Untergruppen* (1939), [DOI 10.1007/BF01580283](https://doi.org/10.1007/BF01580283): classical constancy result for finite groups with trivial centre.
- P. Bettelini, *Automorphism towers of arbitrary finite period* (2026), [DOI 10.5281/zenodo.25402299](https://doi.org/10.5281/zenodo.25402299): infinite-group constructions showing why finiteness matters.

## References

- Paper: Hazel Mak, [arXiv:2612.41408](https://arxiv.org/abs/2612.41408).
- OpenAlex: [W7254525857](https://openalex.org/W7254525857); `cited_by_count = 0`, measured on 2026-12-27.
- Semantic Scholar did not return a usable citation count during this audit (HTTP 429).
