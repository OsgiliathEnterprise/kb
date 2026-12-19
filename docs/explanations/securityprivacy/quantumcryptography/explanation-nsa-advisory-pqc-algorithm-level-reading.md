---
title: 'Decoding the NSA PQC Advisory: What Breaks, What Survives, and the Migration
  Order'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://words.filippo.io/nsa-advisory/
date: 2026-12-03
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Decoding the NSA PQC Advisory: What Breaks, What Survives, and the Migration Order

Filippo Valsorda's [What to Make of the NSA Advisory](https://words.filippo.io/nsa-advisory/) (2 Dec 2026) is the most concrete practitioner-level decoding of the [NSA's 1 December 2026 PQC advisory](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md). The NSA deliberately does not name affected algorithms; Valsorda reads them out of the advisory's inventory list by exclusion. His three-part summary:

1. **256-bit elliptic curves (P-256 and Curve25519/X25519/Ed25519) are likely broken or significantly weaker than assumed.**
2. **RSA and P-384 *might* be fine as an interim solution** — but only a stopgap; attacks improve and quantum computers are still coming.
3. **ML-DSA and ML-KEM are doing fine** and are exactly what to move to ASAP, much faster than previously planned.

## Reading the inventory list by exclusion

The advisory tells organizations to record algorithms "particularly checking for algorithms not approved in CNSA 2.0 or CNSA 1.0 (e.g., DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated Diffie-Hellman groups, pairing-based cryptography)." Valsorda's reading:

- **P-256 is explicitly called out by exclusion** (only P-384/P-521 are approved for ECC), and **Ed25519 is the only EdDSA in the NIST specs** — so the Curve25519 family (X25519/Ed25519) is implicated alongside P-256.
- **RSA is *not* called out** — a notable absence that positions it as an acceptable stopgap.
- "Pairing-based cryptography" is preponderantly over curves with ~256-bit prime subgroup order — another hint the loss is 256-bit ECC specifically. (BLS12-381's name is misleading: its group order is **255 bits**.)
- "DSA" and "deprecated Diffie-Hellman groups" mean finite-field DSA/DH, already effectively gone from TLS/WebPKI/SSH — no new information there.

The message reading between the lines: **this is a "get off 256-bit elliptic curves" advisory.**

## The hybrid policy reversal: RFC 10024 / X25519MLKEM768

The most operationally significant line, per Valsorda: *"If needing a hybrid key exchange, configure according to IETF RFC 10024 specifications."* This is explicitly **against all previous NSA recommendations** — the agency had taken an anti-hybrid position (simplicity) and now endorses the hybrid because it is the most widely available solution.

Verified: [RFC 10024, "Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3"](https://datatracker.ietf.org/doc/rfc10024/) is an IETF **Proposed Standard (August 2026)**, published from `draft-ietf-tls-ecdhe-mlkem` — i.e., the X25519MLKEM768 hybrid key exchange. Valsorda calls this commendable policy and suggests it shows the earlier anti-hybrid stance was a simplicity expedient, "which should probably lead to some retrospective about a lot of FUD from certain parties."

## Stopgap hierarchy for authentication

The NSA knows PKI rollouts to ML-DSA cannot complete in weeks (ML-DSA support is nowhere near as available as X25519MLKEM768), so it names the stopgaps: **verify RSA 3072 ("RSA 3K³") or P-384 as root base sizes** when updating infrastructure (footnote: 2048 may be required for legacy support). The implied priority order:

1. ML-DSA if you can do it;
2. else RSA 3072 / P-384;
3. else RSA 2048 as last resort.

Note the asymmetry: **PQ confidentiality (ML-KEM) is the first priority, but PQ authentication moved from "later" to "now"** — auth is only secure once *no* vulnerable anchor remains in the chain. CNSA 2.0 itself allows only ML-KEM and ML-DSA as general-purpose algorithms, with the top-level parameters **ML-KEM-1024 / ML-DSA-87** (uniformly targeting 256-bit security). The fact that the NSA's top-level message is "PQC" rather than "CNSA 2.0" (relegated to a footnote) suggests there is **no new concern about ML-DSA or ML-KEM themselves**.

## Harvest-now-decrypt-later, and the "no need to panic" statement

"Adversaries are already collecting encrypted information to decrypt once the capabilities become available" — non-PQ connections (largely secured by P-256 and X25519) **might be retroactively compromised much sooner than anticipated**, which is why PQ confidentiality rollout outranks everything else in cryptography.

A companion ONCD/NSA/CISA joint statement says the recent "SI advances do not present an immediate and widespread threat" to that cryptography. Valsorda's reading: no need to panic-buy ammo (correct), but *immediate and widespread* can be parsed as "the attack is barely practical — it takes time and few organizations have the money to run it now, and may become widespread if it improves." The threat may be immediate but not yet widespread.

## Concrete action list (Valsorda's own rollout)

1. Drop 256-bit ECC key exchange ASAP — concretely, move TLS to **X25519MLKEM768** (RFC 10024).
2. Prepare to require **ML-DSA or RSA 3072/P-384** for authentication in private PKIs.
3. Accelerate full transition to ML-DSA + ML-KEM everywhere, prioritized over all other cryptography work (RCEs may still matter more than cryptography).
4. Plan contingencies in case attacks against ECC and/or RSA improve or materialize over the coming weeks/months.
5. Get ready to **rotate WebPKI certificates** and update your TLS/ACME stack.
6. Update **OpenSSH to 10.6** and rotate to `ssh-mldsa44-ed25519` keys (see [OpenSSH's post-quantum KEX page](../ssh/explanation-openssh-post-quantum-kex-migration.md) for the KEX side).

## Relation to the lattice-cryptanalysis result

The advisory landed the day after a new theoretical result on lattices. Valsorda stresses that result is **completely theoretical** and should not have gotten as much attention as it did — if anything, it shows the labs *are* looking at ML-DSA/ML-KEM and this is the best they found (see [PQ-SAFE: Anthropic's lattice cryptanalysis](explanation-pq-safe-anthropic-lattice-cryptanalysis.md)).

![Algorithm status after the Dec 2026 NSA advisory](explanation-nsa-advisory-pqc-algorithm-level-reading.svg)

## References

- [What to Make of the NSA Advisory — Filippo Valsorda (words.filippo.io, 2 Dec 2026)](https://words.filippo.io/nsa-advisory/)
- [NSA press release — Immediate Transition to Post-Quantum Cryptography (1 Dec 2026)](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
- [Immediate Actions to Push Toward Post-Quantum (advisory PDF, media.defense.gov)](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF)
- [RFC 10024 — PQ/T Hybrid Key Agreement Mechanisms for TLS 1.3 (IETF, Aug 2026)](https://datatracker.ietf.org/doc/rfc10024/)
- [ONCD/NSA/CISA joint statement on recent advances in cryptographic capabilities](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/)
