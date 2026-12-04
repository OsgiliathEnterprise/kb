---
title: The Post-Quantum Migration Deadlines of December 2026 — What Actually Broke,
  What Moved, and Why Key Exchange Is Urgent
diataxis: Explanation
domain: security-privacy
topic: tls-ssl
source: DEV.to Tech News
source_url: https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8
date: 2026-12-04
keywords:
- knowledge-base
- tls-ssl
- security-privacy
- explanations
---
# The Post-Quantum Migration Deadlines of December 2026 — What Actually Broke, What Moved, and Why Key Exchange Is Urgent

## The one-line version
Nothing in the early-December 2026 news cycle **broke** RSA-2048, elliptic-curve cryptography, or the post-quantum standards. What changed is the **deadline**: governments, Google, Cloudflare, and Let's Encrypt now want migration to quantum-resistant crypto sooner, because of harvest-now-decrypt-later (HNDL) — adversaries can record encrypted traffic today and decrypt it once a cryptographically relevant quantum computer exists.

## The announcements, separated by category
Most of the confusion comes from reading five separate stories as one:

| Announcement | Addressed to | What it says | Dates |
| --- | --- | --- | --- |
| ONCD/NSA/CISA joint statement (2 Dec) | Industry and government broadly | Undisclosed discoveries affect "some cryptography currently in use"; threat not "immediate and widespread" | None set; cites Executive Order 14412 |
| NSA advisory PP-26-4956 (2 Dec) | National Security Systems, DoW, Defense Industrial Base | "Immediately accelerate" the move to PQC; larger classical keys such as RSA-3072 as a stopgap | No CNSA 2.0 date or algorithm changed (per PQC Handbook summary) |
| Cloudflare, "Post-quantum cryptography is still safe" (1 Dec, updated 3 Dec) | Customers and the wider Internet | Anthropic's papers are "purely theoretical"; no practical threat to deployed cryptosystems | Fully post-quantum target moved **2029 → 2027** |
| Let's Encrypt (3 Dec) | ACME client developers and subscribers | ML-DSA certificates via Merkle Tree Certificates; RSA-3072 and P-384 as recommended client defaults | MTC general availability aimed at **early February 2027** |
| Chrome Security Team, "Keeping HTTPS Connections Safe in Chrome" (3 Dec) | Website operators and CAs | Stop trusting **ECDSA P-256 CA keys**; full-page interstitial after the date; move server keys off P-256; adopt `X25519MLKEM768` | **15 March 2027**, stated as an intention |
| Anthropic lattice papers (30 Nov) | Cryptographers | Quasi-polynomial quantum algorithms for lattice problems incl. search Module-LWE; asymptotic only | None |
| RSA-896 factoring record (19 Sep) | Cryptographers | Classical GNFS ported to GPUs; no effect on RSA-2044 — but **RSA-1024 within reach of large GPU fleets** | None |

The joint statement is the most easily misread: it acknowledges an impact on cryptography in use, names **no discovery, no affected system and no deadline**, and its reassurance ("not immediate and widespread") was made "in consultation with these technology companies". The published lattice papers and the RSA-896 record **cannot be assumed** to be the discoveries the government means — nothing published that week lets you rule out an impact on something you run.

## How far the research results actually reach
- **Anthropic's four lattice papers** (discovered by an internal research Claude model, with a Lean 4 formalization): the first gives a quantum algorithm solving search Module-LWE in quasi-polynomial time for every fixed rank. That matters because an efficient solver for Module-LWE or Module-SIS "would undermine ML-DSA's security, while ML-KEM only relies on Module-LWE". Cloudflare estimates running it on deployed parameters "would require more resources than are available in our galaxy". The two companies read the long-term picture differently — Anthropic says the results "lower our long-term confidence in structured lattices"; Cloudflare says they don't indicate a fundamental flaw. An ops team doesn't need to pick a side: **the disagreement itself is an argument for hybrid key exchange**.
- **RSA-896**: Steve Weis, with Claude porting CADO-NFS to GPUs — ~10 days on up to 2048 GPUs (~30 GPU-years at Anthropic). No meaningful GNFS runtime improvement, no RSA-2044 impact. But the record shows **RSA-1024 keys are vulnerable to many actors with datacenter-level GPU fleets**. If you still have 1024-bit RSA anywhere, that is the finding from this batch that applies to you *today*.
- Latacora's read of the NSA advisory: the "discoveries" probably mean an advance in cryptanalysis of common elliptic curves such as P-256 and Curve25519. The Anthropic speedup shows up on much larger problems than ML-KEM/ML-DSA use — not a practical break yet, certainly no reason to avoid rolling out PQ alternatives. "The sky isn't falling. You're running out of warnings."

## Why key exchange is urgent and signatures are slower
RFC 10024 notes that any passive observer with a cryptographically relevant quantum computer can recover an ECDH ephemeral scalar — so a TLS session whose key came from classical ECDHE alone **can be recorded today and decrypted later**. That's the HNDL problem, and it's a key-establishment problem.

A signature is different: it protects authenticity rather than confidentiality, so recording traffic today gives an attacker nothing to decrypt later. But forged signatures matter for verifiers that are **hard to update** — firmware, software-update chains, private CAs. If someone learns to forge your signatures, they can get a device to accept a fake update for as long as it trusts the vulnerable algorithm.

NIST approved both halves on 13 August 2024:

| Standard | Role | Derived from | Algorithm |
| --- | --- | --- | --- |
| FIPS 203 | Key encapsulation (key establishment) | CRYSTALS-KYBER | ML-KEM |
| FIPS 204 | Digital signatures, module-lattice-based | CRYSTALS-Dilithium | ML-DSA |

## Adoption numbers (December 2026)
- **Quantum Aether**: about 6 in 10 responding sites in the Tranco top 10,000 negotiate `X25519MLKEM768`.
- **Cloudflare**: 73% of human traffic to its network uses post-quantum encryption.
- Chrome and Firefox both offer `X25519MLKEM768`; CloudFront supports it.

## What to do now (the convergent advice)
1. **Deploy hybrid key exchange**: enable the `X25519MLKEM768` group for TLS 1.3 and verify a compatible client actually negotiates it. For most web apps, use a managed CDN/LB with a modern TLS policy that enables it — but check what the CDN negotiates with browsers **and** with your origin.
2. **Make signature algorithms configurable** and plan ML-DSA (FIPS 204) rollouts starting with the verifiers that are hardest to update (firmware, update chains, private CAs). Figure out how they'll trust new keys and retire old ones.
3. **Verify what your endpoints actually negotiate** — don't assume. Watch for **CVE-2026-2673** (Low-severity OpenSSL bug): a hybrid-capable server can still negotiate a classical group with some clients.
4. **Know where TLS terminates** and how you'd upgrade each terminator if an algorithm breaks. List the places you'd have to change and who can change each one — include the origin; if the CDN is supposed to be the only way in, check whether clients can reach it directly.
5. **Retire RSA-1024 now** — that's the one finding with a target you can act on today.
6. Start with the connections that carry data you'll still care about in a few years (HNDL is a patience problem, not a speed problem).

## Related notes
- [Cloudflare Becomes a Public Certificate Authority — GlobalSign Root, ACME+ARI, and Merkle Tree Certificates](explanation-cloudflare-public-ca-mtc-post-quantum.md) — the MTC mechanism Let's Encrypt's February 2027 GA will use
- [The eMudhra d=4 Incident: How Weak ECDSA Private Exponents Were Almost Found (and Finally Were)](explanation-emudhra-weak-ecdsa-keys-small-private-d.md) — a reminder that classical CA key hygiene is still the weak link

## References
- [December 2026 PQC News: Accelerating Your Migration Strategy (DEV.to)](https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8)
- [The post-quantum right answers for December 2026 (Latacora)](https://www.latacora.com/blog/post-quantum-right-answers-december-2026/)
- [Keeping HTTPS Connections Safe in Chrome (Google Security Blog)](https://blog.google/security/keeping-https-connections-safe-in-chrome/)
- [Post-quantum cryptography is still safe (Cloudflare)](https://blog.cloudflare.com/pq-is-still-safe/)
- [Let's Encrypt: cryptographic algorithms update, 3 December 2026](https://letsencrypt.org/2026/12/03/crypto-algorithms.html)
- [CISA/ONCD/NSA joint statement on recent advances in cryptographic and cybersecurity capabilities](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-in-cryptographic-and-cybersecurity-capabilities)
- [Steve Weis: RSA-896 factoring record](https://saweis.net/posts/rsa-896.html)
- [Anthropic lattice papers repository](https://github.com/anthropics/formal-math/tree/main/lattices)
- [RFC 10024 (Hybrid key exchange, X25519MLKEM768)](https://www.rfc-editor.org/rfc/rfc10024.html)
- [OpenSSL security advisory CVE-2026-2673](https://openssl-library.org/news/secadv/20260313.txt)
