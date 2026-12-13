---
title: Post-Quantum Key Exchange in Tailscale v1.106 — Hybrid WireGuard + ML-KEM-768
  Handshake
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://tailscale.com/blog/pqc-key-exchange
date: 2026-12-04
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Post-Quantum Key Exchange in Tailscale v1.106 — Hybrid WireGuard + ML-KEM-768 Handshake

Tailscale client release **v1.106** (2 December 2026) introduces the first concrete step of Tailscale's transition to post-quantum cryptography: a **hybrid handshake** that adds an ephemeral [ML-KEM-768](https://csrc.nist.gov/pubs/fips/203/final) key agreement on top of the standard WireGuard handshake. The protocol change was reviewed by cryptographer Deirdre Connolly.

## Context: why now

The release follows the NSA's 1–2 December 2026 advisory urging immediate transition to PQC, in which frontier AI labs privately disclosed "recent discoveries that impact the security of some cryptographic systems currently in use" (see [NSA Advises Immediate Transition to Post-Quantum Cryptography](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md)). Tailscale began its PQC transition earlier in 2026; the hybrid handshake is step one, with more PQC work planned for the following year.

## How the hybrid handshake works

Two devices that both run v1.106 or later automatically use the hybrid handshake when establishing a tunnel:

1. **Standard WireGuard operations** proceed as before (X25519-based).
2. The handshake **adds an ephemeral ML-KEM-768 key agreement step** — the same lattice KEM selected in NIST's FIPS 203 standardization.
3. The resulting session keys are derived from both contributions, so they remain safe **as long as either WireGuard or ML-KEM-768 is immune to attack**. An attacker would have to break *both* primitives to recover keys.

This mirrors the hybrid strategy major web browsers and service providers adopted for PQC within TLS (e.g., X25519 + ML-KEM key shares in the same ClientHello).

## Compatibility and fallback

- If **either** device runs a version earlier than v1.106, the connection **falls back to the standard WireGuard handshake** — no configuration change is required on either side.
- The upgrade is therefore incremental: protection grows as fleet adoption crosses 100%.

## What it protects against

The explicit goal is defense against **harvest-now-decrypt-later (HNDL)** attacks: traffic recorded *today* from updated Tailscale clients cannot be decrypted in the future even if WireGuard's classical cryptography is later broken, because the attacker would also need to break ML-KEM-768.

## Key properties worth noting

| Property | Value |
| --- | --- |
| PQC primitive | ML-KEM-768 (FIPS 203), ephemeral per handshake |
| Composition | Hybrid with standard WireGuard — security = min of both, not either-or |
| Backward compatibility | Automatic fallback to plain WireGuard handshake with older peers |
| Threat model addressed | Harvest-now-decrypt-later on recorded tunnel traffic |
| Rollout | Automatic for v1.106+ peers; no operator configuration |

## Protocol construction, and why only Tailscale can do this

The changelog specifies the handshake as **ML-KEM-768 in Noise IKhfs** (the noise_hfs spec), i.e. the lattice KEM is folded into a defined Noise construction rather than bolted on ad hoc. The deeper constraint: WireGuard intentionally has **no algorithm negotiation** — both sides run a fixed algorithm set, and changing an algorithm means updating every endpoint to a new protocol version (per the original WireGuard design paper). Tailscale can extend the handshake only because it ships the client on **both ends** of every connection and runs its own WireGuard implementation; a generic WireGuard peer pair cannot adopt this without a protocol version bump (which is what the in-progress WireGuard v2 "versioned crypto" work is for — see related note).

## Scope: what v1.106 does *not* cover

Per Tailscale's PQC documentation (validated 3 Dec 2026), the hybrid handshake protects **device-to-device tunnel traffic only**:

- **Control plane** — the device ↔ coordination-server connection still uses a Noise protocol with classical X25519; post-quantum key exchange there is "in progress".
- **Signatures** — features relying on signatures (e.g., Tailnet Lock's Ed25519 node-key signatures) are not post-quantum yet. Signatures carry less immediate HNDL risk (forgery affects new connections, not recorded traffic), so they trail key exchange in the rollout.
- **HTTPS certificates** — `tailscale cert` issues Let's Encrypt certificates for ECDSA P-256 keys; not post-quantum.
- **Two FAQ points worth knowing:** Tailscale does **not** use WireGuard's PSK option (the hybrid handshake removes the need to distribute and manage per-peer symmetric keys), and shortening key expiry or rotating node keys does **not** mitigate HNDL — an adversary who recorded a handshake can recover its session keys from that handshake alone, so only adding a post-quantum secret to the handshake helps.

Rollout note: 1.106.0–1.106.2 were release candidates for testing; the feature ships in the stable v1.106 series on all platforms. To get protection across a tailnet, update **every** device to v1.106+ — no configuration changes needed.

## Related KB notes

- [WireGuard post-quantum PSK mitigation](../networksecurity/explanation-wireguard-post-quantum-psk-mitigation-v2.md) — alternative PQ mitigations using WireGuard's pre-shared key slot and the in-progress WireGuard v2 "versioned crypto" design.
- [NSA PQC immediate-transition advisory (Dec 2026)](explanation-nssa-pqc-immediate-transition-advisory-dec2026.md) — the regulatory driver for this class of change.

![Tailscale PQC hybrid handshake](explanation-tailscale-pqc-hybrid-handshake-mlkem768.svg)

## References

- [Post-quantum key exchange in Tailscale v1.106 (Tailscale blog, Dec 2026)](https://tailscale.com/blog/pqc-key-exchange)
- [Post-quantum cryptography — Tailscale docs (validated 3 Dec 2026)](https://tailscale.com/docs/concepts/post-quantum-cryptography)
- [Tailscale changelog — v1.106 stable (ML-KEM-768 / Noise IKhfs)](https://tailscale.com/changelog)
- [NSA: Immediate transition to post-quantum cryptography (Dec 2, 2026)](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
- [ML-KEM (FIPS 203) — NIST](https://csrc.nist.gov/pubs/fips/203/final)
