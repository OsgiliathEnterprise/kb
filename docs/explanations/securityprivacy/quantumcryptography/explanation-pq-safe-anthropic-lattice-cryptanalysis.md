---
title: 'Post-Quantum Cryptography Is Still Safe: Anthropic''s Lattice Cryptanalysis
  Explained'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews (Cloudflare Blog)
source_url: https://blog.cloudflare.com/pq-is-still-safe/
date: 2026-12-01
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Post-Quantum Cryptography Is Still Safe: Anthropic's Lattice Cryptanalysis Explained

## Overview
On 2026-11-30, Anthropic published several mathematics papers (four papers, ~541 pages, with a Lean 4 formalization, in its [formal-math repository](https://github.com/anthropics/formal-math/tree/main/lattices)) on lattice-based cryptography. The main result: new quantum algorithms that may help tackle the hard lattice problems underlying the deployed post-quantum standards **ML-KEM** (FIPS 203, encryption) and **ML-DSA** (FIPS 204, signatures). Cloudflare's analysis (2026-12-01): the work is purely theoretical, requires hardware that does not exist, and changes nothing about deployed systems — "Your encrypted data and Internet connections are still safe."

## The Hard Problems at Stake
ML-KEM's security rests on **Module-LWE** (Learning With Errors); ML-DSA additionally relies on **Module-SIS** (Short Integer Solution). Both are computational problems over lattices. An efficient solver for either would undermine the corresponding standard. Anthropic's algorithm reportedly solves random instances of search Module-LWE for module lattices of polylogarithmic rank over power-of-two cyclotomic rings in quasi-polynomial time — a novel mathematical technique that connects methods from different research fields (found, per reporting, by an internal Claude research model).

## Why It Is Not a Practical Threat
Two independent barriers make the attack irrelevant to current deployments:

1. **Hardware does not exist.** The straightforward implementation needs a quantum computer with *billions* of logical qubits. Today's machines have on the order of thousands; breaking even classical cryptography would require roughly 10×–100× more. Quantum computers are far more likely to break RSA/elliptic curves before lattices.
2. **Runtime is "galactic."** The speed-up only materializes asymptotically at enormous scale. For realistic parameter sizes it is not even truly quasi-polynomial — it is exponential when scaling security levels. Attacking ML-DSA with the new method would be orders of magnitude slower than the best known *classical* attacks: estimated complexity around 2^x for x > 1000, versus a target security level of 2^128 for the smaller ML-DSA instance.

## Parameter-Level Analysis: Why n = 256 Stays Safe For Now

The Lean 4 formalization spells out exactly where the new theorems apply — and real ML-KEM sits far outside that range:

| | Real ML-KEM | Where Anthropic's ML-KEM theorems apply |
| --- | --- | --- |
| Ring degree `n` | 256 (fixed) | `n ≥ 2^29` for key recovery, `n ≥ 2^30` for message recovery |
| Modulus `q` | 3329 (= 13 · 256 + 1) | any prime with `13n ≤ q ≤ 2^n` |
| Runtime | n/a | `2^(c · log2(n)^2)` — quasi-polynomial, but in `n` |
| Machine | n/a | large-scale quantum computer |

Two structural reasons the speedup does not reach deployed parameters:

- **ML-KEM scales by rank, not by ring degree.** Moving 512 → 768 → 1024 raises the module rank `k` (2, 3, 4) while `n` stays at 256. The new speedup only kicks in as `n` grows; in the general Module-LWE theorem the rank sits in the exponent to the eighth power (`2^(c · rank^8 · log2(n)^2)`). CIRG's footnote makes exactly this point: ML-KEM and ML-DSA "reach higher security levels by increasing the number of components (the rank k) while keeping n=256 fixed."
- **The cost floor is still galactic.** CIRG estimates the attack costs far more than 2^1000 quantum operations even against ML-KEM-512, the smallest parameter set — "even under assumptions favorable to the attacker." One HN commenter estimated ML-DSA-44 would take ~3×10^275 years on a machine doing 10^18 operations/second.

**Buried good news:** the same papers found *no* improvement in classical attacks on any mainstream lattice cryptosystem, and *no* improvement in quantum attacks on unstructured lattices (FrodoKEM is the best-known example). CIRG called that "meaningful evidence" for the post-quantum security of unstructured-lattice systems.

## What It Does Mean
- **AI-assisted cryptanalysis is now a real research force.** Modern AI systems act as aggregators of human knowledge — no human can read every math/crypto paper, but AI can connect dots between communities. Expect faster discovery of improved attacks and new techniques; this reinforces rather than undermines confidence in well-chosen standards.
- **Standards carry deliberate security margins.** If a cryptosystem is fundamentally secure, no AI or quantum computer will ever break it; AI changes *how quickly we understand its exact security level*, not whether it is secure.
- **Positive byproducts from the same papers:** better worst-case foundations for LWE/SIS, faster algorithms for other (non-standard) lattice problems, and foundations for new primitives — fully homomorphic encryption, publicly deniable encryption, lattice-based attribute-based encryption (Cloudflare used a pre-quantum version in early regionalization services), and indistinguishability obfuscation.

## Deployment Context (Cloudflare's Own Posture)
Cloudflare began its PQ migration in 2019, enabled post-quantum encryption for all websites/APIs in 2022, and as of this post **73% of human traffic** to Cloudflare is post-quantum encrypted. The takeaway for operators: continue planned PQ adoption — the research event does not change the roadmap, it validates the margin-based design of FIPS 203/204.

## Operator Checklist: Verify Your Own Hybrid KEX

Deployed SSH/TLS already runs hybrid key exchange (ML-KEM + classical), so the session key depends on both halves — a lattice attack alone breaks nothing. To verify your own setup (from the DEV.to analysis):

```bash
# 1. Which ML-KEM kex algorithms does this OpenSSH build offer?
ssh -Q kex | grep -E 'mlkem|sntrup'
# mlkem768x25519-sha256

# 2. What did the last connection actually use?
ssh -v user@host exit 2>&1 | grep 'kex: algorithm'
# debug1: kex: algorithm: mlkem768x25519-sha256

# 3. What is the server configured to allow?
sudo sshd -T | grep kexalgorithms

# 4. TLS side: does the server offer hybrid groups?
openssl s_client -connect example.com:443 -groups X25519MLKEM768 </dev/null 2>&1 | grep -i 'group'
```

OpenSSH version landmarks: 9.0 (April 2022) made the sntrup/X25519 hybrid the default; 9.9 added `mlkem768x25519-sha256`; **10.0 (April 2025) made it the default**; 10.6 brought `WarnWeakCrypto` to `sshd_config`. If you see "WARNING: connection is not using a post-quantum key exchange algorithm," upgrade the server — do not silence it with `WarnWeakCrypto no-pq-kex`.

## Relevance to Our Domain
This is a calibration reference for security planning under AI-accelerated cryptanalysis: novel attacks on deployed primitives will increasingly be theoretical-first and impractical-second, with responsible disclosure. The decision framework — (a) does the attack require infeasible hardware? (b) is it slower than best classical attacks at real parameters? — separates genuine urgency from headlines. It also complements our [QMA/QCMA oracle-separation note](explanation-qma-qcma-oracle-separation-quantum-cryptography.md): both show that "quantum hardness" claims need careful, assumption-level scrutiny rather than headline reading.

## References
- [Cloudflare Blog: Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
- [Anthropic formal-math lattices repository (papers)](https://github.com/anthropics/formal-math/tree/main/lattices)
- [CIRG Initial Assessment of Anthropic's Findings on Lattice Cryptography](https://cirg.org/statements/1/)
- [Cloudflare: Lattice crypto primer](https://blog.cloudflare.com/lattice-crypto-primer/)
- [Is ML-KEM Broken? Why Anthropic's Lattice Attack Won't Touch Your SSH or TLS (DEV.to)](https://dev.to/alanwest/is-ml-kem-broken-why-anthropics-lattice-attack-wont-touch-your-ssh-or-tls-3p78)
- [OpenSSH post-quantum page](https://www.openssh.org/pq.html)
