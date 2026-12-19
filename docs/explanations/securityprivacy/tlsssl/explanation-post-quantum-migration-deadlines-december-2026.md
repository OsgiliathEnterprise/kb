---
title: The Post-Quantum Migration Deadlines of December 2026 — What Actually Broke,
  What Moved, and Why Key Exchange Is Urgent
diataxis: Explanation
domain: security-privacy
topic: tls-ssl
source: DEV.to Tech News
source_url: https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8
date: 2026-12-14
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
| Joint statement, Amazon/Anthropic/Apple/Cloudflare/Google/Microsoft/OpenAI/Oracle (3 Dec) | Operators and governments | "Strongly support" the US government guidance; urge migration to NIST PQC standards "as soon as possible"; the companies are working to help implement it across the internet | None set |
| Chrome Security Team, "Keeping HTTPS Connections Safe in Chrome" (3 Dec) | Website operators and CAs | Stop trusting **ECDSA P-256 CA keys**; full-page interstitial after the date; move server keys off P-256; adopt `X25519MLKEM768` | **15 March 2027**, stated as an intention |
| Anthropic lattice papers (30 Nov) | Cryptographers | Quasi-polynomial quantum algorithms for lattice problems incl. search Module-LWE; asymptotic only | None |
| RSA-896 factoring record (19 Sep) | Cryptographers | Classical GNFS ported to GPUs; no effect on RSA-2044 — but **RSA-1024 within reach of large GPU fleets** | None |

The joint statement is the most easily misread: it acknowledges an impact on cryptography in use, names **no discovery, no affected system and no deadline**, and its reassurance ("not immediate and widespread") was made "in consultation with these technology companies". The published lattice papers and the RSA-896 record **cannot be assumed** to be the discoveries the government means — nothing published that week lets you rule out an impact on something you run.

## How far the research results actually reach
- **Anthropic's four lattice papers** (discovered by an internal research Claude model, with a Lean 4 formalization): the first gives a quantum algorithm solving search Module-LWE in quasi-polynomial time for every fixed rank. That matters because an efficient solver for Module-LWE or Module-SIS "would undermine ML-DSA's security, while ML-KEM only relies on Module-LWE". Cloudflare estimates running it on deployed parameters "would require more resources than are available in our galaxy". The two companies read the long-term picture differently — Anthropic says the results "lower our long-term confidence in structured lattices"; Cloudflare says they don't indicate a fundamental flaw. An ops team doesn't need to pick a side: **the disagreement itself is an argument for hybrid key exchange**.
- **RSA-896**: Steve Weis, with Claude porting CADO-NFS to GPUs — ~10 days on up to 2048 GPUs (~30 GPU-years at Anthropic). No meaningful GNFS runtime improvement, no RSA-2044 impact. But the record shows **RSA-1024 keys are vulnerable to many actors with datacenter-level GPU fleets**. If you still have 1024-bit RSA anywhere, that is the finding from this batch that applies to you *today*.
- Latacora's read of the NSA advisory (Dec 2): the "discoveries" probably mean an advance in cryptanalysis of common elliptic curves such as P-256 and Curve25519. The Anthropic speedup shows up on much larger problems than ML-KEM/ML-DSA use — not a practical break yet, certainly no reason to avoid rolling out PQ alternatives. "The sky isn't falling. You're running out of warnings." His more precise reading of the advisory's inventory language: it calls out **P-256 by exclusion** (only P-384/P-521 remain approved for ECDH/ECDSA) and names **EdDSA/Ed25519**, which "implicates X25519/Curve25519/Ed25519 along with P-256" — while **RSA is not called out** and pairing-based cryptography (mostly ~256-bit subgroups) adds another hint the loss is 256-bit ECC specifically. His bottom line: 256-bit ECC key exchange is "likely broken or significantly weaker than we thought"; RSA-3072/P-384 are a stopgap, not an answer; ML-KEM/ML-DSA are fine and should be adopted "much quicker than we had planned".

## Why key exchange is urgent and signatures are slower
RFC 10024 notes that any passive observer with a cryptographically relevant quantum computer can recover an ECDH ephemeral scalar — so a TLS session whose key came from classical ECDHE alone **can be recorded today and decrypted later**. That's the HNDL problem, and it's a key-establishment problem.

A signature is different: it protects authenticity rather than confidentiality, so recording traffic today gives an attacker nothing to decrypt later. But forged signatures matter for verifiers that are **hard to update** — firmware, software-update chains, private CAs. If someone learns to forge your signatures, they can get a device to accept a fake update for as long as it trusts the vulnerable algorithm.

NIST approved both halves on 13 August 2024:

| Standard | Role | Derived from | Algorithm |
| --- | --- | --- | --- |
| FIPS 203 | Key encapsulation (key establishment) | CRYSTALS-KYBER | ML-KEM |
| FIPS 204 | Digital signatures, module-lattice-based | CRYSTALS-Dilithium | ML-DSA |

## Hybrid key exchange: the actual mechanics

[RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) (Standards Track, August 2026) defines three hybrid groups for TLS 1.3: `X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024` — ML-KEM combined with an elliptic-curve exchange, secure as long as *at least one* component holds. No single algorithm covers all three open uncertainties (quantum break of curves, lattice confidence erosion, undisclosed government discoveries); a hybrid covers each unless two land at once.

Cost: an `X25519MLKEM768` client share is 1216 bytes (1184 ML-KEM + 32 X25519), server share 1120 bytes. **OpenSSL 3.5.0+ (8 April 2025) already defaults to it**: ML-KEM/ML-DSA/SLH-DSA added, default supported-groups prefer hybrid, default keyshares `X25519MLKEM768` + X25519.

### Verify what each terminator actually negotiates

Requires an OpenSSL **3.5 or later client** (the release that added ML-KEM). Per terminator:

```bash
openssl version
printf 'GET / HTTP/1.1\r\nHost: <host>\r\nConnection: close\r\n\r\n' | openssl s_client -connect <host>:443 -tls1_3 -groups X25519MLKEM768 -brief
printf 'GET / HTTP/1.1\r\nHost: <host>\r\nConnection: close\r\n\r\n' | openssl s_client -connect <host>:443 -tls1_3 -brief
```

Procedure: (1) confirm client build ≥ 3.5; (2) run the group-restricted handshake — it can only complete if the terminator accepts `X25519MLKEM768`; a failure is an *open question*, not proof of absence (rule out connectivity, TLS 1.3 support, ciphersuites, client auth first; rerun with `-trace`); (3) run the unrestricted handshake and read which group the default client lands on; (4) done when every terminator passes step 2 with its policy group and step 3 reports the same group. The `Connection: close` request body matters — non-interactive `s_client` runs can close prematurely or hang without it.

### CVE-2026-2673: a hybrid-capable server that settles for less

OpenSSL [advisory of 13 March 2026](https://openssl-library.org/news/secadv/20260313.txt), rated **Low**: TLS 1.3 servers on OpenSSL 3.5/3.6 whose group configuration uses the `DEFAULT` keyword can settle on a classical group (e.g. X25519) when the client's *initial keyshare* omits the hybrid — even though both sides support it. Fixed in **3.5.6 and 3.6.2** (3.6.0/3.6.1 affected); until you upgrade, spell out the group list without `DEFAULT`. Note: a clean pass on the `s_client` checks above does *not* clear this bug — modern clients offer `X25519MLKEM768` in their initial keyshare by default, so the defect only triggers with older-client initial keyshares.

## CNSA 2.0 systems need ML-KEM-1024, not OpenSSL's default

CNSA 2.0 general-use algorithms are **ML-KEM-1024 and ML-DSA-87**. The NSA "will not require NSS developers to use hybrid certified products"; where TLS hybrid key exchange is needed, the only RFC 10024 group using ML-KEM-1024 is `SecP384r1MLKEM1024`. An NSS endpoint negotiating `X25519MLKEM768` from OpenSSL defaults does not meet that bar.

## This week's checklist (verification procedure consolidated)

1. Run the `s_client` checks above against every TLS terminator you own.
2. Search server configs for `DEFAULT` in the group list (CVE-2026-2673 exposure).
3. Check whether any certificate in your chain has an **ECDSA P-256 CA key** — Chrome stops trusting those on 15 March 2027; get a replacement from a non-P-256 CA (ideally CNSA 1.0 compliant) before then.
4. If you still run **RSA-1024** anywhere: that's the finding from this batch that applies to you today (post-RSA-896).
5. Find out whether your signature algorithms can change without a code release or hardware swap — that is the slower job.

## Adoption numbers (December 2026)
- **Quantum Aether**: about 6 in 10 responding sites in the Tranco top 10,000 negotiate `X25519MLKEM768`.
- **Cloudflare**: 73% of human traffic to its network uses post-quantum encryption.
- Chrome and Firefox both offer `X25519MLKEM768`; CloudFront supports it.

## Mozilla's Firefox answer (4 Dec) — softer than Chrome, same direction
Mozilla's cryptography engineering team (Dennis Jackson, John Schanck) published "Accelerating Mozilla's post-quantum cryptography transition" on 4 December. Unlike Google, Mozilla did not set a hard de-trust deadline; instead it is accelerating its PQC deployment timeline:

- **Threat framing**: "the nature of the discoveries has not been disclosed to Mozilla, but we understand there has been a substantial advance in classical cryptanalysis of at least one widely deployed public-key cryptosystem." Mozilla assumes such a system "could now be within reach of well-resourced state actors" — an **"immediate but narrow threat"** to high-value targets, consistent with the joint statement's "not immediate and widespread".
- **Key exchange**: Firefox will reorder its TLS key shares to **prefer `X25519MLKEM768`** (available in Firefox since 2024) and promote **P-384 over X25519 and P-256**. For server operators, Mozilla's preference mirrors Google's: hybrid `X25519MLKEM768`, or failing that P-384.
- **Known gaps**: some Firefox components still rely on weaker algorithms — **P-256, Curve25519, and RSA-2048** — and Mozilla is still deciding whether to transition those to stronger classical algorithms in the interim or go all-in on PQC.
- **Post-quantum TLS certs**: enabled in Firefox in November 2026, but since there are no publicly trusted post-quantum CAs yet, they only work for organizations running private CAs on their own networks.
- **Long-term bet**: **Merkle Tree Certificates** — a proposed redesign of TLS certificates that keeps handshakes fast and post-quantum-secure. In the meantime, Mozilla recommends server operators support **ACME** so certificates can be issued and renewed automatically instead of tracked manually.

The practical consequence for web operators: Chrome's 15 March 2027 deadline is the hard external constraint; Firefox's reordering means P-256-only chains will increasingly negotiate weaker or hybrid fallbacks. Both browsers converge on the same target state — `X25519MLKEM768` key exchange, P-384/RSA-3072-or-stronger (CNSA 1.0) signatures.

## What to do now (the convergent advice)
1. **Deploy hybrid key exchange**: enable the `X25519MLKEM768` group for TLS 1.3 and verify a compatible client actually negotiates it. The NSA advisory itself now directs: "If needing a hybrid key exchange, configure according to IETF RFC 10024 specifications" — an explicit endorsement of the hybrid that reverses its previous anti-hybrid position, because X25519MLKEM768 is the most widely available solution. For most web apps, use a managed CDN/LB with a modern TLS policy that enables it — but check what the CDN negotiates with browsers **and** with your origin. For SSH: update OpenSSH to 10.6 and rotate to `ssh-mldsa44-ed25519` keys (Latacora's recommendation).
2. **Make signature algorithms configurable** and plan ML-DSA (FIPS 204) rollouts starting with the verifiers that are hardest to update (firmware, update chains, private CAs). Figure out how they'll trust new keys and retire old ones.
3. **Verify what your endpoints actually negotiate** — don't assume. Watch for **CVE-2026-2673** (Low-severity OpenSSL bug): a hybrid-capable server can still negotiate a classical group with some clients.
4. **Know where TLS terminates** and how you'd upgrade each terminator if an algorithm breaks. List the places you'd have to change and who can change each one — include the origin; if the CDN is supposed to be the only way in, check whether clients can reach it directly.
5. **Retire RSA-1024 now** — that's the one finding with a target you can act on today.
6. Start with the connections that carry data you'll still care about in a few years (HNDL is a patience problem, not a speed problem).

## Related notes
- [Cloudflare Becomes a Public Certificate Authority — GlobalSign Root, ACME+ARI, and Merkle Tree Certificates](explanation-cloudflare-public-ca-mtc-post-quantum.md) — the MTC mechanism Let's Encrypt's February 2027 GA will use
- [The eMudhra d=4 Incident: How Weak ECDSA Private Exponents Were Almost Found (and Finally Were)](explanation-emudhra-weak-ecdsa-keys-small-private-d.md) — a reminder that classical CA key hygiene is still the weak link
- [NSA Advises Immediate Transition to Post-Quantum Cryptography](../quantumcryptography/explanation-nssa-pqc-immediate-transition-advisory-dec2026.md) — the advisory itself and its firmware/root-of-trust emphasis
- [Post-Quantum Right Answers for December 2026](../quantumcryptography/explanation-pqc-right-answers-december-2026-tls-signatures.md) — practitioner checklist framing (X25519MLKEM768 + ML-DSA + switch-readiness inventory)
- [Decoding the NSA PQC Advisory](../quantumcryptography/explanation-nsa-advisory-pqc-algorithm-level-reading.md) — algorithm-level decoding of the advisory
- [P256 Break: What Is Known (December 2026)](../quantumcryptography/explanation-p256-break-what-is-known-december-2026.md) — what is and is not established about the undisclosed discovery

## References
- [December 2026 PQC News: Accelerating Your Migration Strategy (DEV.to)](https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8)
- [Google, Mozilla kicking out P-256 in wake of mystery cryptographic algo weakness (The Register, 4 Dec 2026)](https://www.theregister.com/security/2026/12/04/google-mozilla-kicking-out-p-256-in-wake-of-mystery-cryptographic-algo-weakness/5314707)
- [Accelerating Mozilla's post-quantum cryptography transition (Mozilla Blog)](https://blog.mozilla.org/en/mozilla/post-quantum-transition/)
- [The post-quantum right answers for December 2026 (Latacora)](https://www.latacora.com/blog/post-quantum-right-answers-december-2026/)
- [What to Make of the NSA Advisory (Filippo Valsorda / Latacora, 2 Dec 2026)](https://words.filippo.io/nsa-advisory/)
- [NSA Urging Rapid Transition to Post-Quantum Cryptography (Schneier on Security, 3 Dec 2026)](https://www.schneier.com/blog/archives/2026/12/nsa-urging-transition-to-post-quantum-cryptography.html)
- [Joint statement from Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI, and Oracle (3 Dec 2026)](https://openai.com/index/joint-statement-post-quantum-cryptography/)
- [Keeping HTTPS Connections Safe in Chrome (Google Security Blog)](https://blog.google/security/keeping-https-connections-safe-in-chrome/)
- [Post-quantum cryptography is still safe (Cloudflare)](https://blog.cloudflare.com/pq-is-still-safe/)
- [Let's Encrypt: cryptographic algorithms update, 3 December 2026](https://letsencrypt.org/2026/12/03/crypto-algorithms.html)
- [CISA/ONCD/NSA joint statement on recent advances in cryptographic and cybersecurity capabilities](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-in-cryptographic-and-cybersecurity-capabilities)
- [Steve Weis: RSA-896 factoring record](https://saweis.net/posts/rsa-896.html)
- [Anthropic lattice papers repository](https://github.com/anthropics/formal-math/tree/main/lattices)
- [RFC 10024 (Hybrid key exchange, X25519MLKEM768)](https://www.rfc-editor.org/rfc/rfc10024.html)
- [OpenSSL security advisory CVE-2026-2673](https://openssl-library.org/news/secadv/20260313.txt)
