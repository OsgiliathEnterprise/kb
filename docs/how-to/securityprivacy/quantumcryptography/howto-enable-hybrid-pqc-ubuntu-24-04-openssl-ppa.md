---
title: Enable Post-Quantum Hybrid TLS on Ubuntu 24.04 LTS — Canonical's OpenSSL 3.5
  PQC Test PPA (noble-pq)
diataxis: How-to Guide
domain: security-privacy
topic: quantum-cryptography
source: Developpez
source_url: https://discourse.ubuntu.com/t/early-preview-post-quantum-cryptography-ppa-for-ubuntu-24-04-lts-noble/93084
date: 2026-12-17
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- how-to
---
# Enable Post-Quantum Hybrid TLS on Ubuntu 24.04 LTS via Canonical's PQC PPA

*On 11 Dec 2026 the Ubuntu Crypto Squad published the first **test PPA** bringing NIST post-quantum algorithms to Ubuntu 24.04 LTS (Noble), following the NSA's 1 Dec 2026 "immediate transition" advisory and the CNSA 2.0 deadline of 1 Jan 2027 for new national-security-systems acquisitions. Ubuntu 26.04 LTS already ships PQC by default; this backports the capability to the older LTS.*

## Why now: harvest-now-decrypt-later

Two distinct migration problems with different timelines:

1. **Data in transit (key exchange):** sessions recorded today can be decrypted later when a quantum computer (or a new classical break — see the NSA/Anthropic ML-KEM & ML-DSA cryptanalysis concern) recovers the session key. Upgrading protocols later protects only *future* sessions → **hybrid key exchange today is the priority**.
2. **Software and identity (signatures, roots of trust):** firmware/bootloader signatures and trust anchors have 10–15 year lifetimes; compromise is worse but slower-burning.

Hybrid schemes (classical X25519 **plus** ML-KEM-768) mean an attacker must break *both* problems — safe under regulatory transition periods and implementation-risk concerns for newly standardized primitives.

## What the PPA contains

- **OpenSSL 3.5** (with compatibility package updates) — supports the three NIST PQC algorithms:
  - **ML-KEM** (FIPS 203) — KEM, used for hybrid TLS key exchange
  - **ML-DSA** (FIPS 204 / Dilithium) — signatures
  - **SLH-DSA** (FIPS 205 / SPHINCS+) — conservative hash-based signatures for firmware/code-signing on HSMs
- **TLS 1.3 hybrid key exchange works out of the box, no configuration.** OpenSSL 3.5 prefers **X25519MLKEM768** by default; also supports **SecP256r1MLKEM768** and **SecP384r1MLKEM1024**.
- Within ~6 months the PPA adds **OpenSSH 10** and **GnuTLS**; Nettle and libsodium are under consideration.
- Rollout path: test PPA → **backports** channel → main Ubuntu 24.04 archive. Same approach planned for **Ubuntu 22.04 LTS**.
- Ships alongside: OpenSSH 9.6p1 (24.04 already supports the older hybrid `sntrup761x25519` kex), plus rebuilt consumers (python-certbot, Ruby 3.2, etc.).

Ubuntu release matrix for context:

| Release | Crypto stack | PQ key exchange |
|---------|-------------|-----------------|
| 24.04 LTS (this PPA) | OpenSSL 3.5, OpenSSH 9.6 | X25519MLKEM768 default once PPA installed; sntrup761 already available |
| 26.04 LTS | OpenSSL 3.5 + OpenSSH 10.2 | hybrid X25519+ML-KEM-768 **by default** |
| 26.10 | OpenSSL 4.0 + OpenSSH 10.5 | continued |

## Steps

> ⚠️ Test PPA — Canonical explicitly asks people to test on non-production machines to shake out conflicts before broad deployment.

1. **On a test Ubuntu 24.04 machine**, add the Canonical Foundations Team PQC enablement PPA for noble (`noble-pq`); use the exact `add-apt-repository` line pinned in the stickied Ubuntu Discourse thread (link in References), then:

   ```bash
   sudo add-apt-repository ppa:canonical-foundations/noble-pq   # verify exact name on Launchpad
   sudo apt update
   sudo apt install -y openssl libssl3   # pulled from the PPA
   ```

2. **Verify the upgrade and algorithm availability:**

   ```bash
   openssl version                 # expect OpenSSL 3.5.x
   openssl list -kem-algorithms     # ML-KEM variants present
   ```

3. **Confirm a hybrid handshake actually negotiates** — the `Server Temp Key` line names the group:

   ```bash
   openssl s_client -connect your-server:443 </dev/null 2>/dev/null | grep "Server Temp Key"
   # Server Temp Key: X25519MLKEM768, 253 bits  →  hybrid PQ KEX negotiated
   ```

   Pin the group while testing server-side readiness:

   ```bash
   openssl s_client -connect your-server:443 -groups X25519MLKEM768 </dev/null
   ```

4. **For SSH**, after the OpenSSH 10 packages land in the PPA, check the negotiated kex is a hybrid:

   ```bash
   ssh -vvv user@host exit 2>&1 | grep -i "kex:\|peer server"
   # expect mlkem768x25519... (or sntrup761x25519... on stock 24.04)
   ```

5. **Server side:** existing RSA/ECDSA certificates keep working — hybrid key exchange is independent of the certificate's signature algorithm. You can keep your current cert while enabling hybrid KEX; deploy ML-DSA certificates only for **private CAs** whose clients support them.

## What is *not* in scope yet

- **No post-quantum root CAs in Ubuntu's `ca-certificates` store.** Public TLS roots come from Mozilla, whose trust policy currently allows RSA/ECDSA keys. On 3 Dec 2026 Mozilla presented its PQ authentication plan for the public web, favoring **Merkle Tree Certificates (MTCs)**, with no public-trust date announced. System trust-store updates still flow via regular `ca-certificates` updates.
- PQC **signatures for distro package/boot trust** are a separate, slower track (see the NSA firmware root-of-trust guidance in [NSA PQC immediate-transition advisory](../../../explanations/securityprivacy/quantumcryptography/explanation-nssa-pqc-immediate-transition-advisory-dec2026.md)).

## Related in this KB

- [Crypto inventory & crypto-agility as the real PQC work](../../../explanations/securityprivacy/quantumcryptography/explanation-pqc-crypto-inventory-crypto-agility.md)
- [Tailscale's ML-KEM-768 hybrid handshake](../../../explanations/securityprivacy/quantumcryptography/explanation-tailscale-pqc-hybrid-handshake-mlkem768.md)
- [OpenSSH post-quantum KEX migration](../../../explanations/securityprivacy/ssh/explanation-openssh-post-quantum-kex-migration.md)
- [PQC migration deadlines, December 2026](../../../explanations/securityprivacy/tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md)

## References

- [Ubuntu Discourse — Early preview: Post-quantum cryptography PPA for Ubuntu 24.04 LTS (Noble)](https://discourse.ubuntu.com/t/early-preview-post-quantum-cryptography-ppa-for-ubuntu-24-04-lts-noble/93084)
- [Canonical — Accelerating Ubuntu's transition to PQC](https://ubuntu.com/blog) (announcement carried by Developpez, 16 Dec 2026)
- [Developpez — Canonical accélère le déploiement de la cryptographie post-quantique sur Ubuntu 24.04 LTS](https://linux.developpez.com/actu/390195/Canonical-accelere-le-deploiement-de-la-cryptographie-post-quantique-sur-Ubuntu-24-04-LTS-conformement-aux-recentes-recommandations-du-gouvernement-US/)
- [HWBusters — Canonical backports post-quantum TLS to Ubuntu 24.04 LTS](https://hwbusters.com/news/canonical-backports-post-quantum-tls-to-ubuntu-24-04-lts-starting-with-an-openssl-3-5-ppa/)
- [Ubuntu Discourse — Post Quantum Support in the upcoming 26.04 LTS](https://discourse.ubuntu.com/t/post-quantum-support-in-the-upcoming-26-04-lts/76840)
