---
title: 'NIST Cryptographic Algorithm Transitions: deadlines and status semantics'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://csrc.nist.gov/projects/crypto-transitions
date: '2026-12-31'
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# NIST Cryptographic Algorithm Transitions: deadlines and status semantics

NIST's page, last updated **2026-12-30**, now states the algorithm statuses and transition dates directly. It says these statuses supersede the transition guidance in SP 800-131A and NIST IR 8547.

![NIST cryptographic transition timeline](nist-crypto-transition-timeline.svg)

## Main transitions

- **Now:** elliptic-curve cryptography on curves smaller than 384 bits, including P-256 and Ed25519, is deprecated. NIST recommends migrating off these curves. Finite-field Diffie-Hellman and MQV with FIPS 186-type parameters are disallowed.
- **After 2027-12-31:** those smaller elliptic curves are disallowed for new protection. Legacy use remains for verifying signatures and recomputing keys for information already protected.
- **After 2028-12-31:** other quantum-vulnerable public-key algorithms, including RSA and elliptic curves on P-384 or larger, are deprecated.
- **After 2032-12-31:** quantum-vulnerable public-key algorithms are planned to be generally disallowed.

The recommended replacements are **ML-KEM (FIPS 203)**, **ML-DSA (FIPS 204)**, and **SLH-DSA (FIPS 205)**. The page also provides machine-readable JSON and CSV catalogs, version 0.1.0, so inventory and migration tooling can consume statuses rather than scraping the HTML tables.

## Status semantics matter

`Acceptable` means approved for the stated use; `deprecated` still permits use but requires risk assessment; `disallowed` means not allowed for that use; `legacy use` permits processing previously protected information but not applying new protection. A migration inventory therefore needs algorithm, parameters, key size, and use—not just an algorithm name.

Related operational context is in [Post-Quantum Migration Deadlines of December 2026](../tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md).

## References

- [NIST: Cryptographic Algorithm Transitions](https://csrc.nist.gov/projects/crypto-transitions)
- [NIST: Transition timelines and algorithm status catalog](https://csrc.nist.gov/projects/crypto-transitions/timelines)
- [NIST machine-readable JSON catalog](https://csrc.nist.gov/csrc/media/Projects/crypto-transitions/data/crypto-status.json)
