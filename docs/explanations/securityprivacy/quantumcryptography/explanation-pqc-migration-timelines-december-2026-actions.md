---
title: 'PQC Migration Timelines, December 2026: Who Moved Which Date, and the Checks
  to Run This Week'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: DEV.to Tech News
source_url: https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8
date: 2026-12-04
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# PQC Migration Timelines, December 2026: Who Moved Which Date, and the Checks to Run This Week

The early-December 2026 news cycle (NSA/ONCD/CISA statements, Anthropic's lattice papers, RSA-896 factoring) made it sound like internet encryption had been broken. It hasn't — what changed is **deadlines**. This note consolidates which organization moved which date, why the urgency is real on a no-quantum timeline, and the concrete verification procedure from the source article (Part 0 of the *Post-Quantum DevOps* series).

## The announcement table (as of 4 December 2026)

| Announcement | Audience | What it says | Dates |
| --- | --- | --- | --- |
| ONCD/NSA/CISA joint statement, 2 Dec | Industry + government | Undisclosed discoveries affect "some cryptography currently in use"; threat not "immediate and widespread" | None set; cites EO 14412 |
| NSA advisory PP-26-4956, 2 Dec | National Security Systems, DoW, defense industrial base | "Immediately accelerate" PQC migration; larger classical keys (RSA-3072) as stopgap | No CNSA 2.0 date or algorithm changed |
| Cloudflare, 1 Dec (updated 3 Dec) | Customers + wider internet | Anthropic papers "purely theoretical", no effect on deployed cryptosystems | **Fully post-quantum target moved 2029 → end of 2027** |
| Let's Encrypt, 3 Dec | ACME developers + subscribers | ML-DSA certificates via Merkle Tree Certificates; RSA-3072 / P-384 as recommended client defaults | **MTC general availability targeted early February 2027** (no firm date) |
| Chrome Security Team, 3 Dec | Website operators + CAs | **Stop trusting ECDSA P-256 CA keys**; full-page interstitial after the date; move server keys off P-256; adopt `X25519MLKEM768` | **15 March 2027** (stated intention) |
| Anthropic lattice papers, 30 Nov | Cryptographers | Quasi-polynomial-time quantum algorithm for search Module-LWE; asymptotic only | None |
| RSA-896 factoring record, 19 Sep | Cryptographers | Claude ported CADO-NFS to GPUs; ~10 days on up to 2048 GPUs (~30 GPU-years); no effect on RSA-2048 | **RSA-1024 now within reach of data-center-level GPU fleets** |

Reading notes: only Cloudflare moved a date it had already stated, and only Chrome set a new hard one. The joint statement names no discovery, system, or deadline — the published lattice papers and RSA-896 record *cannot be assumed* to be what the government means. Anthropic says its results "lower our long-term confidence in structured lattices"; Cloudflare says they "don't indicate a fundamental flaw in ML-KEM or ML-DSA". The disagreement itself is an argument for hybrid key exchange.

## Why key exchange is urgent and signatures are slow

Harvest-now-decrypt-later (HNDL) is a **key-establishment** problem: per [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html), a passive observer with a cryptographically relevant quantum computer can recover the ECDH ephemeral scalar, so classical-ECDHE-only sessions recorded today are decryptable later. Signatures protect authenticity, not confidentiality — recording traffic gives an attacker nothing to decrypt later. Hence:

- **Key exchange**: migrate now (hybrid groups).
- **Signatures**: treat as an *agility* problem — certificate algorithm, key size, and ACME profile must be changeable without a code release or hardware swap. The NSA advisory flags firmware signatures and hardware roots of trust because failing to plan for quantum resistance at acquisition "could require costly hardware replacement".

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

## This week's checklist (from the source)

1. Run the `s_client` checks against every TLS terminator you own.
2. Search server configs for `DEFAULT` in the group list (CVE-2026-2673 exposure).
3. Check whether any certificate in your chain has an **ECDSA P-256 CA key** — Chrome stops trusting those on 15 March 2027; get a replacement from a non-P-256 CA (ideally CNSA 1.0 compliant) before then.
4. If you still run **RSA-1024** anywhere: that's the finding from this batch that applies to you today (post-RSA-896).
5. Find out whether your signature algorithms can change without a code release or hardware swap — that is the slower job.

## How this fits the wider PQC picture

- The NSA advisory itself and its firmware/root-of-trust emphasis: [NSA Advises Immediate Transition to Post-Quantum Cryptography](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md)
- Practitioner checklist framing (X25519MLKEM768 + ML-DSA + switch-readiness inventory): [Post-Quantum Right Answers for December 2026](explanation-pqc-right-answers-december-2026-tls-signatures.md)
- Algorithm-level decoding of the advisory: [Decoding the NSA PQC Advisory](explanation-nsa-advisory-pqc-algorithm-level-reading.md)
- Anthropic's lattice cryptanalysis in isolation: see the PQ-SAFE note cross-referenced from the Right Answers note.

## Key takeaways

- December 2026 moved **dates, not algorithms**: Cloudflare 2029→end of 2027, Let's Encrypt MTC GA ~Feb 2027, Chrome P-256-CA distrust on **15 March 2027**; no published result breaks RSA-2048 or the lattice standards.
- Deploy hybrid key exchange now (`X25519MLKEM768`; `SecP384r1MLKEM1024` under CNSA 2.0) and **verify negotiation per terminator** with OpenSSL ≥ 3.5 `s_client`.
- Audit for CVE-2026-2673 (`DEFAULT` in group lists, OpenSSL 3.5.x/3.6.0–3.6.1), ECDSA P-256 CA keys, and any surviving RSA-1024; treat signatures as a configurability problem.

## References

- [December 2026 PQC News: Accelerating Your Migration Strategy (u11d, source article)](https://dev.to/u11d/december-2026-pqc-news-accelerating-your-migration-strategy-jp8)
- [Chrome Security Team — Keeping HTTPS Connections Safe in Chrome](https://blog.google/security/keeping-https-connections-safe-in-chrome/)
- [OpenSSL security advisory 2026-03-13 (CVE-2026-2673)](https://openssl-library.org/news/secadv/20260313.txt)
- [RFC 10024 — Using X25519MLKEM768 for Key Exchange in TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.html)
- [Cloudflare — Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
- [Let's Encrypt — cryptographic algorithms update, 3 December 2026](https://letsencrypt.org/2026/12/03/crypto-algorithms.html)
- [Steve Weis — RSA-896 factoring record](https://saweis.net/posts/rsa-896.html)
