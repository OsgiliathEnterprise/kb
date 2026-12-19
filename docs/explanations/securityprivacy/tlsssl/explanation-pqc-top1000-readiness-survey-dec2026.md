---
title: 'Post-Quantum TLS in Practice: What the December 2026 Tranco Top-1000 Survey
  Actually Measured'
diataxis: Explanation
domain: security-privacy
topic: tls-ssl
source: DEV.to Tech News
source_url: https://dev.to/qshiftlabs/we-checked-the-top-1000-websites-for-post-quantum-tls-half-are-ready-the-biggest-ones-less-so-5ah6
date: 2026-12-08
keywords:
- knowledge-base
- tls-ssl
- security-privacy
- explanations
---
# Post-Quantum TLS in Practice: What the December 2026 Tranco Top-1000 Survey Actually Measured

QShift Labs ran ~20 short TLS handshakes against port 443 of every site on the **Tranco top-1000 list (Q2Z24, 5 Dec 2026)** — one per TLS version, one per key-exchange group, a few with legacy cipher suites, plus one certificate read. No pages loaded. **771 of 1000 answered** (most of the 229 silent ones are CDN/ad/API hostnames that rank high on a DNS-traffic-derived list). This is the first monthly data point, not a trend — but it grounds the PQC deadline discourse in measured reality rather than vendor claims.

## Headline numbers

| Metric | Result |
| --- | --- |
| Negotiate post-quantum key exchange (almost always hybrid `X25519MLKEM768`) | **63% (489/771)** |
| Also accept the larger ML-KEM-1024 hybrid | 8% (63) |
| Speak TLS 1.3 | 84% (648) |
| Still accept TLS 1.0 or 1.1 | 25% (189) |
| Still allow plain RSA key exchange (no forward secrecy) | 48% (370) |
| Still accept a weak cipher suite | 12% (90) |
| Use a post-quantum **signature** in the certificate | **0** (488 RSA, 276 ECDSA) |

The two-year journey of `X25519MLKEM768` from experiment to default was driven almost entirely by **CDNs and the big TLS libraries enabling it by default** — a site behind Cloudflare, Akamai, or Google's edge gets PQC key exchange without doing anything.

## PQC ≠ up-to-date: the readiness quadrant

PQC key exchange defends against *harvest now, decrypt later*. It does nothing about a server that still accepts TLS 1.0 — weak **today**, not in ten years. Crossing the two axes:

| | Nothing weak today | Something weak today |
| --- | --- | --- |
| **PQC key exchange** | 380 (**49%**) | 109 (14%) |
| **Classic key exchange only** | 128 (17%) | 154 (20%) |

Only half the top 1000 sit in the good corner; one in seven "did the new thing and kept the old problems".

**The top 100 look worse, not better.** Of 76 that answered: the same 63% do PQC key exchange, but only **30% are ready on both counts** — 41% still accept TLS 1.0/1.1, 55% still allow RSA key exchange, 30% still take a weak cipher. The authors' hypothesis: the biggest sites serve smart TVs, payment terminals, old Android devices, and corporate proxies, so they keep legacy protocol versions as a deliberate business choice.

## What did not move: certificates

Zero post-quantum signatures. Expected — browsers do not accept ML-DSA certificates yet, and the encoding problem (how to ship ML-DSA without bloating every handshake) is still being worked in the IETF. **Key exchange was the easy half; authentication is the long tail.** See the companion note on [PQC migration deadlines](explanation-post-quantum-migration-deadlines-december-2026.md) for *why* the deadline pressure is on signatures now (Chrome's P-256 CA deprecation, 15 March 2027).

## Operator checklist (what the survey implies you should do)

1. **Verify PQC key exchange is actually negotiated**, not just configured. On OpenSSL ≥ 3.5, `X25519MLKEM768` is in the default group list; nginx and HAProxy inherit it from there.

   ```bash
   openssl s_client -connect example.com:443 -groups X25519MLKEM768
   ```

   Check the `Server Temp Key:` line of the output for `mlkem768x25519`.
2. **Disable TLS 1.0/1.1** unless you can name the clients that still need them.
3. **Drop RSA key exchange and CBC suites**; keep ECDHE with AES-GCM or ChaCha20-Poly1305.
4. Remember that behind a major CDN steps 1–3 are usually a CDN policy toggle, not a web-server edit — but verify what the CDN negotiates to *both* browsers and origin.

## Reproducible method

The probe is `qshift` (Apache-2.0): `qshift probe example.com` runs the same handshake matrix against one host. Monthly aggregates are published as JSON at qshiftlabs.com/top-sites.json. Because the method is only short handshakes with no page loads and no per-site logging, it is cheap to rerun — a good template for your own fleet-wide TLS posture scans (compare with the TLS cipher/group audit how-to).

## Caveats on interpretation

- 771/1000 denominator: the 229 non-responders are excluded from percentages, so "63% of the web" really means 63% of *answering top* sites.
- Single snapshot (Dec 2026); CDN defaults roll out regionally, so numbers can move fast.
- "Accepts a weak cipher suite" is capability, not negotiated reality — a browser will never pick those, but a downgrade attacker might get one offered.

## References

- [Original survey — qshiftlabs on DEV.to](https://dev.to/qshiftlabs/we-checked-the-top-1000-websites-for-post-quantum-tls-half-are-ready-the-biggest-ones-less-so-5ah6)
- [qshift scanner (Apache-2.0, GitHub)](https://github.com/qshiftlabs/qshift)
- [Monthly totals JSON](https://qshiftlabs.com/top-sites.json)
- [Tranco list](https://tranco-list.eu/)
- Related in KB: [PQC migration deadlines December 2026](explanation-post-quantum-migration-deadlines-december-2026.md), [Tailscale PQC hybrid handshake](../quantumcryptography/explanation-tailscale-pqc-hybrid-handshake-mlkem768.md), [RFC 10024 hybrid key exchange](https://www.rfc-editor.org/rfc/rfc10024.html)
