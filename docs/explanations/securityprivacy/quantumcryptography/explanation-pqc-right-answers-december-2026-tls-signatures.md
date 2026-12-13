---
title: Post-Quantum Right Answers for December 2026 — X25519MLKEM768, ML-DSA, and
  the Switch-Readiness Inventory
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://www.latacora.com/blog/post-quantum-right-answers-december-2026/
date: 2026-12-04
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Post-Quantum Right Answers for December 2026 — X25519MLKEM768, ML-DSA, and the Switch-Readiness Inventory

Latacora's [December 2026 update](https://www.latacora.com/blog/post-quantum-right-answers-december-2026/) to their standing PQC guidance lands in the same week as the [NSA's "immediate transition" advisory](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md). Their framing: *"The sky isn't falling. You're running out of warnings, and it's time to fix this."* This note captures their practitioner checklist — what to enable now, where, and how to be ready if an algorithm breaks tomorrow.

![PQC rollout map: TLS termination inventory, X25519MLKEM768 key exchange, ML-DSA signatures](explanation-pqc-right-answers-december-2026-tls-signatures.svg)

## Why the urgency changed in December 2026

Two drivers, per Latacora's reading of the [NSA advisory](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) and the ONCD/NSA/CISA [joint statement on recent advances](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/):

1. **AI labs found weaknesses in cryptography people use today** — undisclosed, with the industry given time to act. Latacora (citing [Filippo Valsorda's analysis](https://words.filippo.io/nsa-advisory/)) reads this as a probable advance in **classical cryptanalysis of common elliptic curves such as P-256 and Curve25519** — i.e., the threat may not require a quantum computer at all.
2. **[Anthropic's lattice paper](https://github.com/anthropics/formal-math/blob/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf)** is an impressive academic result, but its speedup shows up on much larger problems than ML-KEM and ML-DSA use — **not a practical break yet**, and no reason to delay PQ rollouts. (See also [PQ-SAFE: Anthropic's lattice cryptanalysis](explanation-pq-safe-anthropic-lattice-cryptanalysis.md).)
3. AI is speeding up the search for better attacks, including quantum ones — the migration clock is running faster than it was in 2024.

## The right answers (the actual checklist)

### 1. Know where TLS terminates — and how you'd upgrade each terminator

If an algorithm breaks, you must be able to say exactly which boxes terminate TLS and who can change each one. **At a minimum: enable the `X25519MLKEM768` key-exchange group for TLS 1.3** ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html)) and **verify that a compatible client actually negotiates it**. For most web apps, use a managed CDN or load balancer with a modern TLS policy — the provider rolls out fixes at the edge for you.

Adoption state of the art (per Latacora's citations):

- [Chrome](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html) and [Firefox](https://firefox-admin-docs.mozilla.org/reference/policies/postquantumkeyagreementenabled/) offer `X25519MLKEM768`; [CloudFront](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/secure-connections-supported-viewer-protocols-ciphers.html) supports it.
- [Quantum Aether's survey](https://ather-quantum.com/adoption?lang=en): about **six in ten** responding sites in the Tranco top 10,000 negotiate it.
- [Cloudflare](https://blog.cloudflare.com/pq-is-still-safe/): **73% of human traffic** to its network uses post-quantum encryption.

Check both directions at your CDN: what it negotiates with browsers *and* what it negotiates with your origin.

### 2. Signatures: use ML-DSA if you can, starting with the hardest verifiers

[ML-DSA](https://csrc.nist.gov/pubs/fips/204/final) (FIPS 204) is the signature answer. The threat model differs from key exchange: if someone learns to **forge your signatures**, they can get a device to accept a fake update *for as long as it trusts the vulnerable algorithm*. So prioritize **verifiers that are hardest to update**: firmware, software-update channels, and private certificate authorities. Figure out how those verifiers will come to trust new keys and retire old ones — this is the same acquisition-time problem the NSA advisory flags for firmware roots of trust.

### 3. Harvest-now-decrypt-later changes your prioritization

Someone can record your traffic today and try to decrypt it years from now. **Start with the connections that carry data you'll still care about then** — long-lived, high-sensitivity flows first, not just the highest-traffic ones.

## Be ready to switch

The closing question Latacora pushes: *if a break comes out tomorrow, would you rather patch one thing or fifty?* Build the inventory now:

1. List every place an algorithm change would be needed (edge, origin, internal TLS, signature verifiers, firmware).
2. For each, record **who can change it** and how long it takes.
3. Include the origin — if a CDN is supposed to be the only entry point, verify clients can't reach the origin directly (an unpatched origin behind a patched edge defeats the whole exercise).

## How this fits the wider PQC picture

- The NSA advisory itself and its firmware/root-of-trust emphasis: [NSA Advises Immediate Transition to Post-Quantum Cryptography](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md)
- Algorithm-level decoding of the advisory (which primitives are implicated, RFC 10024 hybrid endorsement): [Decoding the NSA PQC Advisory](explanation-nsa-advisory-pqc-algorithm-level-reading.md)
- What a hybrid handshake looks like in a real product: [Tailscale v1.106 post-quantum key exchange (ML-KEM 768)](explanation-tailscale-pqc-hybrid-handshake-mlkem768.md)
- Choosing algorithm families: How to select a post-quantum algorithm family; prioritizing encrypt-vs-sign migration: Prioritizing post-quantum migration

## Key takeaways

- The December 2026 shift is the **classical-cryptanalysis disclosure** (probable P-256/Curve25519 advance), not quantum hardware — PQ migration is now urgent even on a no-quantum timeline.
- Two concrete moves: enable + verify `X25519MLKEM768` at every TLS terminator; adopt ML-DSA starting with hard-to-update verifiers (firmware, update channels, private CAs).
- The differentiator is the **switch-readiness inventory** — one patch point beats fifty when a break lands.

## References

- [The post-quantum right answers for December 2026 (Latacora, source article)](https://www.latacora.com/blog/post-quantum-right-answers-december-2026/)
- [RFC 10024 — Using X25519MLKEM768 for Key Exchange in TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.html)
- [FIPS 204 — Module-Lattice Digital Signature Standard (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final)
- [NSA press release — immediate PQC transition](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
- [Filippo Valsorda — reading the NSA advisory](https://words.filippo.io/nsa-advisory/)
