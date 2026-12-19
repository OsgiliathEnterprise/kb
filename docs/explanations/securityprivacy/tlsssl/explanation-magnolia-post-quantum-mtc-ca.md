---
title: 'Magnolia: A Free European Post-Quantum CA Based on Merkle Tree Certificates'
diataxis: Explanation
domain: security-privacy
topic: tls-ssl
source: HackerNews
source_url: https://blog.magnolia-ca.eu/hello/
date: 2026-12-18
keywords:
- knowledge-base
- tls-ssl
- security-privacy
- explanations
---
# Magnolia: A Free European Post-Quantum CA Based on Merkle Tree Certificates

On 2026-12-17, **Geomys** (Filippo Valsorda's cryptography/infrastructure company) announced **Magnolia**, a public **post-quantum certification authority** operated from Europe on its own hardware. Magnolia will issue **Merkle Tree Certificates (MTCs)** via **ACME (RFC 8555)**, free forever, with no separate sign-up, aiming to become a built-in option in widely used ACME clients. Team: Filippo Valsorda (co-author of the MTC draft, Go crypto maintainer, Static CT API designer), Daniel McCarney (Rustls/Go-TLS maintainer, ACME co-author, ex-Let's Encrypt), Ryan Sleevi (ex-Chrome WebPKI policy lead), Ben Cartwright-Cox (BGP.Tools).

## Why MTC instead of plain PQ certificates

Post-quantum **signatures and keys are huge**. A traditional **ML-DSA-44 certificate chain with Certificate Transparency is ~13.3 kB**; the equivalent **MTC can be as small as ~2,300 bytes** — a ~5.8x reduction. All major browsers have indicated MTCs are the way forward for the Web PKI rather than substituting big PQ keys into today's X.509 + CT chains, whose bandwidth/storage/operational costs would be prohibitive.

MTCs ([draft-ietf-plants-merkle-tree-certs](https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/)) are a new generation of X.509 certificates that move most certificate data into a **transparency Merkle tree**: clients validate against a tree root published in the transparency log, fetching only small inclusion proofs for the chain they see. This shifts trust from "believe the CA" toward "verifiable against a public log" — reducing how much any individual CA must be trusted.

## Operational and ecosystem details

- **ACME-based issuance**, no sign-up; experimental test services already offered to ACME client / TLS stack developers; certificates testable via Chrome Canary's testing root store.
- **HSMs from Crypto4A**, chosen for post-quantum readiness: key backups, **FIPS 140-3 Level 3** validation, PQ attestation of correct key generation. Longer-term: *transparency-log-aware signing* so even a compromised CA cannot conceal issued certificates from the MTC transparency log.
- Geomys credentials: maintains the Go standard library's crypto code (first FIPS 140-3 validated module with ML-KEM support), runs the **Sunlight** Static CT log (used for ~48% of WebPKI certificates), production tlog witnesses for Google's witness programme.
- Eligibility path: **Phase 2 of Chrome's Quantum Resistant Root Program** (CQRP). No GA dates committed; timeline framed in "days and weeks".
- Sustainability: free for subscribers, funded by commercial services to other CAs.
- Sovereignty angle: European operation (hardware, legal framework, key stewardship) to reduce Web PKI concentration — complements Cloudflare's own MTC-first CA application.

## Consequences for operators

1. Keep **ACME clients and TLS servers current** — MTC issuance presupposes updatable ACME tooling (and likely ARI support).
2. Watch the MTC IETF draft and Chrome CQRP announcements; early MTC test roots land in Chrome Canary, so QA pipelines that pin roots or lint certificates (e.g. ZLint-based) need MTC-awareness.
3. Post-quantum migration pressure is accelerating (see related notes on PQC deadlines) — an MTC-based free CA removes "cost" as an excuse for delay on the PKI side.

## References

- [Magnolia announcement blog](https://blog.magnolia-ca.eu/hello/)
- [Merkle Tree Certificates IETF draft](https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/)
- [Chrome Quantum Resistant Root Program](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/)
- Related KB notes: `explanation-cloudflare-public-ca-mtc-post-quantum.md`, `explanation-post-quantum-migration-deadlines-december-2026.md` (same folder)
