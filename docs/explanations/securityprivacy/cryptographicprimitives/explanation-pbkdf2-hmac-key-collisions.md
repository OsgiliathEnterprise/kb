---
title: PBKDF2 Inherits HMAC Key Collisions
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: 'arXiv: PBKDF2 Inherits HMAC Key Collisions (arXiv:2612.13554)'
source_url: https://arxiv.org/abs/2612.13554
date: 2026-12-09
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# PBKDF2 Inherits HMAC Key Collisions

## Overview
Milan Broz (arXiv 2612.13554, submitted 8 Dec 2026) documents a structural property of **PBKDF2-HMAC** that is absent from both the standard and the guidance: because PBKDF2 keys HMAC with the password in every iteration, PBKDF2 **inherits HMAC's key collisions** — distinct passwords can produce identical derived keys, regardless of salt and iteration count.

## Problem Statement
HMAC is not injective in its key, for two mechanical reasons:
- **Zero-padding collisions**: a key shorter than the hash block size is padded with zero bytes, so many short keys share one padded representation.
- **Long-key collisions**: a key longer than the block size is replaced by its hash, collapsing the long-key space onto the digest space.

PBKDF2 passes the password straight in as the HMAC key in every iteration, so both collision types propagate directly to its output. Neither **RFC 8018** nor **NIST SP 800-132** describes these collisions.

## Key Contribution
- Formal description of the two PBKDF2 collision classes (zero-padding and long-key), inherited from HMAC key pre-processing.
- Proof that inheritance holds **independently of salt and iteration count** — salting and stretching do not remove the equivalence classes.
- **Concrete demonstrations of both collision types using OpenSSL**.
- Extension of the finding to **scrypt**, which uses PBKDF2 internally and therefore carries the same collisions.
- Practical guidance: applications that use PBKDF2 output to **verify or identify binary input of variable length** should mitigate these collisions (two distinct inputs mapping to one derived value is an equality-forgery primitive in that setting).

## Technical Approach
The analysis works at the HMAC key interface: the prescribed pre-processing (zero-pad short keys, hash long keys) is many-to-one, and PBKDF2's construction (HMAC keyed with the password, iterated) preserves the indistinguishability of collided keys exactly. Demonstrations are built against OpenSSL's PBKDF2-HMAC implementation, confirming both classes in practice.

## Practical Mitigations
- **Pre-hash the password/key before PBKDF2** (e.g., feed a digest of the password as the HMAC key). This is the standard community fix discussed on the PHC list: it removes both the zero-padding equivalence (appending `0x00` bytes to a short password) and the long-key collapse, because a fixed-length digest is neither padded nor re-hashed.
- **Mind the effective search-space cap**: RFC 8018 Appendix B.1.1 already warns that for HMAC-SHA-1, keys longer than the 512-bit block are hashed to 160 bits, so the derived key's effective entropy is capped at the digest size regardless of `dkLen`.
- **Treat trailing NULs as significant**: passwords that differ only by trailing zero bytes (below the block size) are one equivalence class — relevant whenever inputs are C strings or fixed-width buffers.
- **Switch primitives where possible**: memory-hard functions (scrypt mitigates only cost, **not** these collisions; Argon2id does not key an HMAC with the password this way) or at minimum apply the pre-hash mitigation above.

## Relevance to Our Domain
PBKDF2 remains a default in many authentication and key-derivation stacks. The takeaway for platform audits: PBKDF2's salt/iteration parameters address brute-force cost, **not** key injectivity; any use of PBKDF2 as a content identifier or verifier over variable-length input needs explicit collision mitigation.

## References
- Paper: https://arxiv.org/abs/2612.13554
- RFC 8018 (PKCS #5 v2.1), §5.2 and Appendix B.1.1: https://www.rfc-editor.org/info/rfc8018/
- Prior art on HMAC key padding/pre-hashing: https://mathiasbynens.be/notes/pbkdf2-hmac and https://lists.openwall.net/phc-discussions/2014-03-07/11
- Related: [[explanation-mac-unforgeability-and-attack-models]], [[explanation-aead-composition-order-tradeoffs]]
