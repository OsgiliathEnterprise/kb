---
title: 'Bits-of-Security Arithmetic of the December 2026 ECC Rumor: N/2 to N/3, Why
  P-384 Restores 128 Bits'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://www.johndcook.com/blog/2026-12-05/dlp-attack/
date: 2026-12-06
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Bits-of-Security Arithmetic of the December 2026 ECC Rumor: N/2 to N/3, Why P-384 Restores 128 Bits

The December 2026 cryptanalysis rumor cluster (see [The P-256 Break Rumors of December 2026](explanation-p256-break-what-is-known-december-2026.md)) reached its most concrete — still unconfirmed — formulation on 2026-12-05 via John D. Cook: **a new algorithm reportedly reduces the security of an N-bit elliptic-curve key from N/2 bits to N/3 bits, and nothing has changed regarding RSA**. This note explains what that single sentence means quantitatively and why it makes P-384 the recommended stopgap.

## What "bits of security" means

- Security is measured against **breaking an AES key of that length**: "85 bits of security" means an attack costs about as much computation as brute-forcing AES-85.
- It is a **logarithmic scale**: each extra bit **doubles** the work. Going from 128 to 85 bits is a factor of 2^43 — roughly a **ten-trillion-fold** reduction in cost.
- Cook's energy analogy for calibrating the number: brute-forcing 128-bit security would require enough energy to **boil all the water on Earth**; 85-bit security requires enough energy to **bring a lake to a boil** — his back-of-envelope cost estimates range from **$10 million to $1 billion USD** depending on hardware assumptions.

## The N/2 → N/3 model, applied

| Curve | Key size | Believed security | Rumored security (N/3) | Practical reading |
| --- | --- | --- | --- | --- |
| P-256 / secp256k1 / Ed25519 | 256-bit | 128 bits | **~85 bits** | State-actor-adjacent budget territory, not script-kiddie territory |
| P-384 | 384-bit | 192 bits | **~128 bits** | Back to where 256-bit curves were supposed to be |
| P-521 | 521-bit | 256 bits | ~173 bits | Comfortable margin |
| RSA-3072 | — | 128 bits | **unchanged** | The rumor explicitly does not affect RSA |

Two consequences follow immediately:

1. **P-384 is not random advice.** Under the N/3 model a 384-bit key delivers 128 bits of security — exactly the level 256-bit keys were trusted to provide. The NSA has recommended P-384 for years; Cook notes the speculation that the agency has known about the attack for a decade, which would retroactively explain a recommendation that otherwise looked paranoid.
2. **RSA-3072/4096 stopgap advice is consistent.** If only curve DLP is affected, classical RSA sizes stand. This matches the NSA advisory's posture (larger classical keys as a stopgap) and Latacora's reading that the affected family is 256-bit ECC specifically.

## The Bitcoin-specific fallout (Justin Drake's $10M rule)

Bitcoin addresses are secured by ECDSA over secp256k1 — a 256-bit curve, i.e. the ~85-bit-security rumor target. Bitcoin security researcher **Justin Drake** posted the cost-threshold framing: *"If you hold less than $10M in assets, no action is currently required. Sit tight, and do not fall for scams. Small wallets are safe."* The $10M figure lines up with Cook's attack-cost estimates: an attacker needs to spend more to crack the curve than the loot is worth, so **only high-value targets are economically exposed** under this model. Note the two failure modes of that reasoning: attack costs are conjectural, and attacks only get cheaper.

![Rumored ECC security collapse N/2 to N/3](diagram-ecc-security-n2-n3.svg)

## Epistemic status — read this before acting

- There is **no public paper**. N/3 is one of several circulating models (int08h's companion note catalogs alternatives: 2^64–2^85 operation estimates, ~256-bit subgroup-order as the common thread).
- "Broken" is a cryptographer's word: an N/3 result is a **little-b break** — dramatic, but at 85 bits still far beyond any ordinary adversary. It is *not* the SIKE-style big-B break where a laptop recovers the key in hours.
- The model says nothing yet about **Curve25519, pairings, BLS signatures, VRFs/VOPRFs, or FROST** — an anonymous NBC-sourced claim did name Curve25519 alongside P-256, which the N/3 rumor neither confirms nor excludes.
- The **decision does not depend on resolving the rumor**: for long-lived 256-bit ECC keys (SSH, PGP, CA/leaf certs, wallets), moving to P-384, RSA-4096, or hybrid/PQ key types is cheap insurance under every scenario above. See [How to Find and Upgrade SSH and PGP Keys Using P-256, ED25519, and Curve25519](../../../how-to/securityprivacy/ssh/howto-upgrade-ssh-pgp-keys-p256-ed25519-post-quantum.md).

## See also

- [The P-256 Break Rumors of December 2026: What Is Actually Known](explanation-p256-break-what-is-known-december-2026.md) — the timeline, joint statement, and severity ladder
- [The Post-Quantum Migration Deadlines of December 2026](../tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md) — deadlines and vendor announcements
- [Practical Quantum Safe Bitcoin (PQSB): PoW-based quantum-safe spends, levels and benchmarks](../../../examples/securityprivacy/quantumcryptography/example-pqsb-quantum-safe-bitcoin-spends.md) — a concrete answer for the Bitcoin exposure this note quantifies

## References

- [John D. Cook — Cryptography rumors are getting more specific](https://www.johndcook.com/blog/2026-12-05/dlp-attack/)
- [John D. Cook — Rehabilitating P-384](https://www.johndcook.com/blog/2026-12-03/the-rehabilitation-of-a-curve/)
- [John D. Cook — Measuring cryptographic strength in liters of boiling water](https://www.johndcook.com/blog/2025-09-02/cryptographic-strength/)
- [Justin Drake on X — small Bitcoin wallets are safe](https://x.com/drakefjustin/status/2128545577956782355)
