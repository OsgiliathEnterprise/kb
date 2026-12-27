---
title: 'Step-Reduced SHA-512 Collision Attacks: What Paper 2026/3595 Does and Does
  Not Mean'
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: HackerNews
source_url: https://eprint.iacr.org/2026/3595
date: '2026-12-27'
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# Step-Reduced SHA-512 Collision Attacks

Sitong Yuan and Hongbo Yu's preprint reports new collision attacks against **step-reduced** SHA-512. This is cryptanalytic progress against reduced-round versions of the compression function; it is **not** a practical collision attack against full 80-step SHA-512 and does not imply that ordinary SHA-512 passwords, signatures, or TLS uses are broken.

## Results and verification boundaries

| Reduced steps | Claim | Reported search cost | Memory | Verification |
|---|---|---:|---:|---|
| 37 | Practical standard-IV collision attack | `2^52.39` compressions | 99.29 MiB | Concrete colliding message pairs |
| 38 | Practical standard-IV collision attack | `2^53.58` compressions | 7.06 GiB | Concrete colliding message pairs |
| 39 | Improved theoretical attack | `2^93.01` compressions | 40 MiB, zero precomputation | A concrete semi-free-start collision matches the fixed intermediate state; this is not presented as a full practical standard-IV 39-step collision |

SHA-512 has 80 compression steps. The paper's two-block standard-IV framework fixes a common first block and searches for two distinct second blocks whose reduced compression results match. “Standard IV” describes the attack's initial-state constraint; it must not be confused with attacking the complete hash function.

![Fixed-intermediate-state framework for step-reduced SHA-512 attacks](sha-512-step-reduced-collision-attacks.svg)

## Techniques that drove the improvements

- **Shorter message-difference structures:** the new trails end one step earlier than previous work.
- **SAT-based characteristic search:** early A-word differences are fixed to zero, and steps 12–17 are controlled at 38 steps. Independent bit conditions after step 16 fall from 86 to 53 at 37 steps and from 126 to 75 at 38 steps.
- **Message modification and matching:** a two-level early-abort filter on `CV[0]` rejects 99.88% of invalid chaining values immediately at 37 steps; cache-grouped window-bitmap matching is used at 38 steps.
- **Two-word pinning for 39 steps:** targeted SAT search, a free `A3` choice, and bucketed bit-by-bit search reduce the theoretical cost from roughly `2^101` to `2^93.01` compressions.

## Why this matters

The results measure remaining security margin and improve automated differential-cryptanalysis methods involving SAT/SMT, message modification, fixed intermediate states, and time–memory trade-offs. They are research evidence about reduced-round SHA-2, not a deployment advisory.

The paper also discloses substantial AI assistance with implementation, detail refinement, and manuscript polishing under the authors' direction; the authors remain responsible for the results.

## References

- [Cryptology ePrint Archive: New Collision Attacks on SHA-512, paper 2026/3595](https://eprint.iacr.org/2026/3595)
- [Full paper PDF](https://eprint.iacr.org/2026/3595.pdf)
