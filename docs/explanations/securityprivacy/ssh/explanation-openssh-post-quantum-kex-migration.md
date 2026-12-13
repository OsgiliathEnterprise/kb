---
title: 'OpenSSH Post-Quantum Key Exchange: Hybrid KEX Defaults, the 10.1 Warning,
  and WarnWeakCrypto'
diataxis: Explanation
domain: security-privacy
topic: ssh
source: HackerNews
source_url: https://www.openssh.org/pq.html
date: 2026-12-03
keywords:
- knowledge-base
- ssh
- security-privacy
- explanations
---
# OpenSSH Post-Quantum Key Exchange: Hybrid KEX Defaults, the 10.1 Warning, and WarnWeakCrypto

OpenSSH's official [Post-Quantum Cryptography page](https://www.openssh.org/pq.html) documents where SSH stands on quantum-resistant key agreement — and why a new warning in OpenSSH 10.1 matters operationally even though cryptographically-relevant quantum computers (CRQCs) don't exist yet.

## Version timeline for PQ key agreement (KexAlgorithms)

| Release | Date | Change |
|---------|------|--------|
| 9.0 | April 2022 | First PQ KEX **by default**: `sntrup761x25519-sha512` |
| 9.9 | 2024 | Added second PQ KEX: `mlkem768x25519-sha256` |
| 10.0 | April 2025 | `mlkem768x25519-sha256` becomes the **new default** scheme |
| 10.1 | October 2025 | Warns when a **non-PQ** key agreement is selected |

The 10.1 warning (shown by default):

```
** WARNING: connection is not using a post-quantum key exchange algorithm.
** This session may be vulnerable to "store now, decrypt later" attacks.
** The server may need to be upgraded. See https://openssh.com/pq.html
```

As of early December 2026 the current OpenSSH portable release is **10.6p2** (5 November 2026), so PQ key exchange has been the default for four years and the non-PQ warning for over a year — any fleet still triggering it is connecting to servers that have not been patched in a long time.

## Silencing the warning — selectively, not globally

The warning can be disabled via the `WarnWeakCrypto` option in `ssh_config(5)`. OpenSSH explicitly recommends silencing it **selectively per host** rather than fleet-wide:

```
Match host unsafe.example.com
    WarnWeakCrypto no-pq-kex
```

## Why "store now, decrypt later" makes this urgent without quantum computers

- The entire privacy of an SSH session depends on key agreement; break the KEX and the whole encrypted session is exposed.
- An attacker does **not** need real-time decryption: they can collect ciphertext today and decrypt it once a CRQC exists ("store now, decrypt later" / harvest-now-decrypt-later). Traffic sent *today* is at risk unless PQ key agreement is used.
- Estimates for CRQC arrival range **5–20 years**, with many observers expecting the mid-2030s. The barriers are viewed as engineering challenges rather than physics.

## Hybrid design: no worse than the classical baseline

Both shipped algorithms are hybrids combining a post-quantum scheme with a classical one:

- `mlkem768x25519-sha256` = **ML-KEM** (PQ) + **ECDH/X25519** (the former OpenSSH default)
- `sntrup761x25519-sha512` = **NTRU Prime 761** (PQ) + **X25519**

The property this buys: even if the post-quantum component is later broken by cryptanalysis, the combined algorithm is **no weaker than the previous best classical algorithm**. OpenSSH also selected PQ algorithms with good safety margins against unknown future attacks.

## Signature algorithms: at risk, but different urgency

Most current signature algorithms (RSA, ECDSA) are also breakable by a CRQC — but there is **no analogous "store now, decrypt later" exposure** for existing traffic. The requirement is simply to retire classical signature keys before CRQCs become reality; OpenSSH plans post-quantum signature support in the future.

## Operational checklist when you see the warning

1. The warning means the **server** offered neither `mlkem768x25519-sha256` nor `sntrup761x25519-sha512`.
2. Check the server's OpenSSH version: **≥ 9.0** supports sntrup; **≥ 9.9** supports mlkem.
3. If the version is sufficient, check whether a `KexAlgorithms` setting has disabled the PQ options.
4. Otherwise upgrade the server — or consciously accept the risk with a targeted `Match host` + `WarnWeakCrypto no-pq-kex`.

## Context in the wider PQC migration wave

This page is the protocol-level counterpart to policy escalations like the [NSA's December 2026 advisory for immediate transition to post-quantum cryptography](../quantumcryptography/explanation-nssa-pqc-immediate-transition-advisory-dec2026.md), and complements CDN-scale deployment work such as [Cloudflare's public CA Merkle Tree Certificates and post-quantum TLS effort](../tlsssl/explanation-cloudflare-public-ca-mtc-post-quantum.md).

![Hybrid PQ key exchange diagram](explanation-openssh-post-quantum-kex-migration.svg)

## References

- [OpenSSH: Post-Quantum Cryptography (official page)](https://www.openssh.org/pq.html)
- [OpenSSH Release Notes](https://www.openssh.org/releasenotes.html) — current portable version tracking (10.6p2, 5 Nov 2026)
- [IETF draft: ML-KEM hybrid key exchange for SSH](https://datatracker.ietf.org/doc/draft-ietf-sshm-mlkem-hybrid-kex/)
- [IETF draft: NTRU Prime KEX for SSH](https://datatracker.ietf.org/doc/draft-josefsson-ntruprime-ssh/)
- [ssh_config(5) — WarnWeakCrypto option](https://man.openbsd.org/ssh_config#WarnWeakCrypto)
