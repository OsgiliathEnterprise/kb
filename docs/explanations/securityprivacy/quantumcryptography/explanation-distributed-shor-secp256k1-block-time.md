---
title: 'Distributed Shor: ECC Key Recovery Inside Crypto Block Times'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: Distributed Shor: ECC Key Recovery Inside Crypto Block Times (arXiv:2612.13694)'
source_url: https://arxiv.org/abs/2612.13694
date: 2026-12-09
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Distributed Shor: ECC Key Recovery Inside Crypto Block Times

## Overview
Khattar, Zalcman, Ekerå, Babbush and Gidney (arXiv 2612.13694, submitted 8 Dec 2026) show that the **post-key phase of Shor's algorithm — the only part that depends on the target public key — can be driven down to a single windowed group operation** by spreading the computation across a fleet of pre-primed quantum computers. Their headline number: for **secp256k1**, at most **13 quantumly-networked** (or **37 classically-networked**) machines suffice to recover a private key in **~21 seconds** on a fast-clock superconducting architecture — inside the block times of most cryptocurrencies.

## The pre-key / post-key split
Shor for the discrete logarithm problem (DLP) decomposes into:

| Phase | Depends on target public key? | Cost |
|---|---|---|
| **Pre-key (priming)** | No — needs only the group description + generator | Expensive; done once, reusable |
| **Post-key** | Yes — needs the specific public key | ~m/w windowed group operations for an m-bit key on one primed machine (window size w qubits) |

The strategic consequence: an adversary primes machines **in advance**, then the primed state can be **re-used to target many distinct private keys one at a time**, paying only the post-key phase per target. This is what makes on-spend attacks (attacking a key only when coins are spent to a fresh address) feasible.

## Two ways to build the fleet
1. **Classical networking only:** each machine independently runs the full pre-key phase, exploiting **Ekerå's multi-run tradeoffs** (short-DLP variants that trade runs vs circuit size). Reaches single-digit-seconds latency for moderate m, but the fleet must be large and **lattice-based post-processing limits scaling in m** at fixed window size w.
2. **Quantum networking:** entangle ~m/w machines **prior to priming**; after that initial entanglement **no further quantum communication is needed**. The computation becomes a single-machine run split across the fleet, and the pre-key phase runs almost as fast as the post-key phase. This shrinks the fleet for arbitrary m.

## Cryptographic implications
- **Bitcoin on-spend attack success probability rises from ~61% to ~96%** — the 21-second recovery comfortably beats the ~10-minute block interval and typical mempool confirmation windows.
- **Ethereum gets a credible on-spend threat for the first time** (~12 s block time previously seemed too tight for post-key recovery).
- Addresses reused or exposed before first spend remain the easier targets; this result extends the deadline pressure to **never-yet-revealed** public keys.
- The result compounds the December 2026 P-256 resource-estimate wave: see [[explanation-p256-break-what-is-known-december-2026]] and [[explanation-ecc-n-over-3-security-margin-december-2026]].

## How this sits against prior resource estimates
Gidney & Ekerå (Quantum 2021, "How to factor 2048-bit RSA integers in 8 hours using 20 million noisy qubits") already noted that windowed modular arithmetic with carry-runway-segmented additions permits **distributing** the computation — two 11M-qubit machines sufficed for RSA-2048 over a 150 qb/s quantum channel. The new work pushes this to the **latency** regime: the goal is no longer minimizing total spacetime volume but compressing the **per-target post-key wall-clock time** below a protocol deadline, which changes the optimal fleet architecture (many primed machines, minimal entanglement, reused primed states).

## Diagram
![Distributed Shor fleet: primed machines, one-shot entanglement, reusable post-key phase](diagram-distributed-shor-fleet.svg)

## Practical takeaways
- "Post-quantum" migration pressure is now **deadline-driven for signers**: any wallet/CA/consensus signer using ECC must assume key recovery inside a block interval once primed fleets exist; encrypt-vs-sign prioritization ([[howto-prioritize-post-quantum-migration-encrypt-vs-sign]]) puts signatures first.
- Key-reuse hygiene (one address per receive, no address reuse) is no longer sufficient — it defends the old 61% window, not the 96% one.
- Watch the assumption list on the estimate itself: fast-clock superconducting architecture, surface-code regime, and the number of machines are estimates for *at most* 13/37 machines; actual engineering margins may widen the fleet, but the latency mechanism (one windowed operation per target) is architecture-agnostic.

## References
- Paper: https://arxiv.org/abs/2612.13694
- Gidney & Ekerå, How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits (Quantum 2021): https://quantum-journal.org/papers/q-2021-04-15-433/
- Ekerå, Quantum algorithms for computing short discrete logarithms (ePrint 2017/077): https://eprint.iacr.org/2017/077
- Network Requirements for Distributed Quantum Computation (Phys. Rev. Research): https://journals.aps.org/prresearch/abstract/10.1103/v9ln-c4v2
- Related: [[explanation-shor-breaks-factoring-and-dlp-period-finding]], [[howto-extract-dlp-exponent-from-shor-periods]], [[example-pqsb-quantum-safe-bitcoin-spends]], [[explanation-nssa-pqc-immediate-transition-advisory-dec2026]]
