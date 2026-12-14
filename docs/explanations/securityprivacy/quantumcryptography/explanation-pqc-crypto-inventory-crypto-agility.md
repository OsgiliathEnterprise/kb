---
title: Post-Quantum Migration Is an Inventory and Crypto-Agility Project, Not a Library
  Swap
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: DEV.to Tech News
source_url: https://dev.to/kjrose/post-quantum-migration-starts-with-an-inventory-not-a-library-swap-2cd6
date: 2026-12-14
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Post-Quantum Migration Is an Inventory and Crypto-Agility Project, Not a Library Swap

The engineering takeaway from the December 2026 cryptanalysis shake-up is **not** "use ML-KEM". It is: *stop hardcoding algorithms*. Swapping a library is a pull request; finding every place your systems depend on RSA or ECC is a project.

## Context: what happened in early December 2026

- **Dec 1, 2026:** Anthropic published four math papers on lattice-based cryptography (with Lean formalizations) touching the problems underpinning ML-DSA/ML-KEM — theoretical, no deployed-systems impact ([Cloudflare's analysis](https://blog.cloudflare.com/pq-is-still-safe/)).
- **Dec 2, 2026:** A joint statement from **NSA, CISA and the White House ONCD** confirmed AI-researchers disclosed weaknesses in cryptography currently in use, assessing they "do not present an immediate and widespread threat" while urging expeditious upgrade. The NSA simultaneously told National Security Systems to **immediately accelerate** PQC transition.
- **Dec 3, 2026:** **Cloudflare announced "Project Quantum Leap"**: fully post-quantum by end of **2027** — two years ahead of its 2029 plan ([blog post](https://blog.cloudflare.com/project-quantum-leap)). NIST said it would revisit migration dates; OpenAI and Anthropic targeted H1 2027 for their own systems.

See also the KB's existing coverage: [NSA immediate-transition advisory](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md), [P-256 break: what is known](explanation-p256-break-what-is-known-december-2026.md), [PQ-SAFE lattice cryptanalysis](explanation-pq-safe-anthropic-lattice-cryptanalysis.md).

## What's actually at risk

Public-key cryptography only: **RSA, Diffie-Hellman, elliptic curve**. Symmetric crypto (AES) is a different, much less dramatic story. Two distinct problems:

1. **Harvest now, decrypt later.** Traffic recorded today can be decrypted whenever capability arrives. If data must stay private for ten years, *your deadline already passed*.
2. **Authentication and signatures.** Certificates, code signing, update verification, SSO signing keys. A practical break here doesn't let an adversary read your traffic — it lets them **be your update server**. "It is entirely possible to have a beautifully encrypted connection to the wrong person."

## The replacements already exist

NIST finalized the first three PQC standards in August 2024:

- **ML-KEM (FIPS 203)** — key establishment
- **ML-DSA (FIPS 204)** — signatures
- **SLH-DSA (FIPS 205)** — hash-based signatures on different mathematical foundations
- **HQC** — selected March 2025 as a backup KEM on different maths, "exactly the point of having a backup"

Hybrid PQC key establishment already runs on a large share of internet traffic (73% of human connections to Cloudflare, per the Project Quantum Leap post). **The algorithms are not the hard part.**

## The hard part: finding where you use crypto

Inventory targets, per the article:

- **TLS termination** — load balancers, reverse proxies, CDNs, "and that one nginx box nobody admits to owning"
- **Identity** — OIDC/SAML signing keys, JWT algorithms (`RS256` and `ES256` both in scope), IdP federation (Entra ID etc.)
- **SSH** — host keys, deploy keys, CI runners
- **Code signing and updates** — release pipeline, plus firmware/embedded devices verifying updates with a hardcoded algorithm
- **Email** — DKIM keys, S/MIME
- **Data at rest with long-lived keys** — backups, archives, partner file transfer
- **Dependencies** — every SDK, payment processor and API you call; **their migration plan is now part of yours**

For each entry record: what it protects, algorithm + key size, owner, and whether it can be changed **without a hardware purchase**. A useful extra column (from the article's discussion): *can this be rotated without a deploy?* — that single answer separates config-change systems from firmware/hardcoded-key cases that need a release cycle, and probably decides the real timeline.

## Build for crypto agility

Make algorithm, key and certificate choices **configuration, not constants**. Make rotation a routine operation. The next deprecation will be easier if this one teaches you that.

## Buying skepticism

Expect a wave of "quantum-safe" products. Ask: which NIST standard is implemented, where in the product, is it on by default, and **what does it negotiate down to** when the peer doesn't support it? "Proprietary quantum encryption" is not an answer.

## References

- [Post-quantum migration starts with an inventory, not a library swap — DEV.to](https://dev.to/kjrose/post-quantum-migration-starts-with-an-inventory-not-a-library-swap-2cd6)
- [PANDAROSE business guide with readiness checklist by system](https://pandarose.com/post-quantum-cryptography-business-2027/)
- [Cloudflare: Project Quantum Leap — fully post-quantum in 2027](https://blog.cloudflare.com/project-quantum-leap)
- [Cloudflare: Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
