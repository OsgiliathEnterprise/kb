---
title: 'The eMudhra d=4 Incident: How Weak ECDSA Private Exponents Were Almost Found
  (and Finally Were)'
diataxis: Explanation
domain: security-privacy
topic: tls-ssl
source: HackerNews
source_url: https://blog.hboeck.de/archives/910-How-I-almost-found-the-eMudhra-d4-Private-Key.html
date: 2026-12-04
keywords:
- knowledge-base
- tls-ssl
- security-privacy
- explanations
---
# The eMudhra d=4 Incident: How Weak ECDSA Private Exponents Were Almost Found (and Finally Were)

The [eMudhra incident](https://emudhra.we-have-a-problem.com/) — a full compromise of private keys belonging to multiple issuing certificates at the eMudhra certificate authority — was the first time in WebPKI history that **issuing CA private keys were outright broken** (as opposed to leaked or misused). The root cause is simple to state: the affected keys use ECDSA on curve **p384r1**, and their private key values `d` were *tiny* — one of them was literally **4**, the others fit in a single byte. An ECDSA private key is just an integer; with `d=4`, anyone can compute it by trying 1, 2, 3, 4.

Hanno Böck's [retrospective](https://blog.hboeck.de/archives/910-How-I-almost-found-the-eMudhra-d4-Private-Key.html) (author of [badkeys](https://badkeys.info/), the tool that scans public keys for known weaknesses) documents how detection was missed *at least four times* — a case study in why weak-key scanning matters.

## The vulnerability class: small private exponents

Two symmetric classes exist:

- **ECDSA with small `d`**: if the private scalar is small, brute-forcing candidate values and checking `k·G == Q` (public key) is trivial. Detection options: blocklist known-small keys, or algorithmic search — **Pollard's Kangaroo/Lambda** or **Baby Step Giant Step (BSGS)** find small discrete logs efficiently.
- **RSA with small private exponent `d`**: broken by **Wiener's attack**. Böck added this check to badkeys after finding it in the wild: **CompleteFTP on Linux generated RSA keys with `d=65537`** — a confusion between public and private exponents (the math still works when swapped, which is how it shipped).

## The four near-misses

1. **Nov 2025** — Theo Buehler filed [badkeys issue #38](https://github.com/badkeys/badkeys/issues/38): "Are elliptic curve keys corresponding to small private keys bad keys?" — the exact check that would have found eMudhra. Böck agreed it was valid and had *already generated test keys for `d` up to 16* on common curves (one of which was the affected key), but kept them out of the blocklist pending a cleaner algorithmic approach.
2. **Dec 2025 (39C3)** — Nadia Henninger suggested Pollard's Kangaroo; BSGS as fallback. Böck judged the implementation too costly for the time and pivoted to RSA findings instead.
3. **boringssl test vectors** — Google's [Wycheproof ECDH p384r1 test set](https://github.com/google/boringssl/blob/main/third_party/wycheproof_testvectors/ecdh_secp384r1_webcrypto_test.json) contains keys with `d=2` and `d=3`, already in the badkeys blocklist (as ECDH). One byte away from `d=4`.
4. **Google's `paranoid_crypto`** — developed by Daniel Bleichenbacher and Pedro Barbosa, it *already implemented BSGS detection of small EC private keys*. Böck reviewed it for feature adoption and missed that check because it wasn't prominent in the README.

## How it was actually found

In August 2026, Alexander Tereschenko opened [badkeys issue #46](https://github.com/badkeys/badkeys/issues/46) asking about `paranoid_crypto`. A security researcher ("Wayne"), who had audited badkeys in October 2026 and hinted at an imminent WebPKI disclosure, read that thread, ran **CCADB certificates through `paranoid_crypto` — and it immediately found the eMudhra certificates**. He reported them to the browser root programs. Böck independently confirmed within hours by noticing Chrome's CRLSet revocation system blocking keys belonging to eMudhra intermediates.

## Detection takeaways (what to run)

- **Scan your CA chain and internal PKI for small private exponents** — both ECDSA (BSGS/Pollard Kangaroo over candidate range) and RSA (Wiener's attack). Both checks are implemented in [badkeys](https://badkeys.info/) and Google's [paranoid_crypto](https://github.com/google/paranoid_crypto).
- **Blocklist known weak keys**, but treat it as a floor: the eMudhra keys were *not* on any blocklist — they needed an algorithmic check.
- Böck's post-incident fix: added all 1-byte `d` values for common curves to the badkeys blocklist, with BSGS planned as the scalable replacement.
- If you operate a CA or internal PKI: key generation should reject small exponents at creation time; this class of bug is a *generator* defect (cf. CompleteFTP's swapped exponents), not an attacker action.

## How this fits the wider eMudhra picture

- What Go did in response — `crypto/x509` now filters chains containing the 8 compromised eMudhra G3 intermediates: [Go Distrusts eMudhra Intermediates (CVE-2026-111943)](explanation-go-emudhra-distrusted-intermediates-cve-2026-111943.md)
- The general threat model for CA-key compromise at scale: TLS threat model: CA, server, client, implementation

## Key takeaways

- eMudhra's issuing keys used **ECDSA p384r1 with private exponents as small as 4** — brute-forceable in microseconds; the first full WebPKI CA key compromise.
- Detection was missed four times (open issue, suggested algorithm, near-miss test vectors, an existing tool with the right check) — weak-key scanning needs **algorithmic checks, not just blocklists**.
- The keys were finally found by running CCADB through `paranoid_crypto`'s BSGS small-`d` check; badkeys now ships both a 1-byte-`d` blocklist and (for RSA) Wiener's attack.

## References

- [How I almost found the eMudhra d=4 Private Key (Hanno Böck, source article)](https://blog.hboeck.de/archives/910-How-I-almost-found-the-eMudhra-d4-Private-Key.html)
- [eMudhra incident disclosure page](https://emudhra.we-have-a-problem.com/)
- [badkeys — insecure public key scanner](https://badkeys.info/)
- [Google paranoid_crypto](https://github.com/google/paranoid_crypto)
- [badkeys issue #38 — small EC private keys](https://github.com/badkeys/badkeys/issues/38)
