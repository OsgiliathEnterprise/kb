---
title: How to Find and Upgrade SSH and PGP Keys Using P-256, ED25519, and Curve25519
diataxis: How-to Guide
domain: security-privacy
topic: ssh
source: HackerNews
source_url: https://sethmlarson.dev/how-to-find-and-upgrade-256-bit-curve-keys
date: 2026-12-05
keywords:
- knowledge-base
- ssh
- security-privacy
- how-to
---
# How to Find and Upgrade SSH and PGP Keys Using P-256, ED25519, and Curve25519

Long-lived keys — SSH and PGP keys included — are the same class of asset as root and intermediate CA certificates. The strongest public signal yet that 256-bit elliptic curves may have been broken arrived on 2026-12-03: Google announced that ECDSA **P-256** root and intermediate CA certificates would no longer be accepted in Chrome after **March 17, 2027** — roughly 100 days of runway for something affecting all CAs and ~25% of web traffic. That is not a move you make without reason.

This is not "drop everything" territory, but a three-month upgrade window is prudent. This note walks through auditing your SSH agent and GPG keyring for 256-bit-curve and ED25519 keys, then upgrading them to the best available alternative — ideally the hybrid post-quantum `mldsa44-ed25519` key type when both your OpenSSH build and your target service support it.

## Step 1: Audit SSH keys registered with your agent

```bash
ssh-add -L | grep -E '^[^ ]*(nistp256|25519)' | grep -vE '^[^ ]*ml-?dsa'
```

This lists P-256, ED25519, and Curve25519 keys loaded in your SSH agent, excluding ML-DSA hybrids (which you do not need to upgrade). Example output:

```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAINzmaKr8fHsDNPeht128GMbA+fe53pjYbPgS0V8dhjfK SSH
```

## Step 2: Audit PGP keys on the keyring

```bash
gpg -k --keyid-format long | grep -E '^(pub|sub|sec|ssb)[#>]? +[^/ ]*(25519|256)' \
  | grep -viE 'ky[0-9]|dil[0-9]|ml-?kem|ml-?dsa'
```

Same idea: surface 256-bit-curve and ED25519 PGP keys while excluding post-quantum hybrids (Kyber, Dilithium, ML-KEM, ML-DSA). An RSA-4096 PGP key is not a concern for *today* — the exposure here is the curve family, not RSA.

## Step 3: Check whether you can generate quantum-safe SSH keys

```bash
ssh -Q key | grep -i mldsa
```

If that prints `mldsa44-ed25519`, your OpenSSH build supports hybrid post-quantum keys. **OpenSSH 10.6 (October 2026) enables the `ssh-mldsa44-ed25519` signature algorithm by default**; earlier builds (e.g. Ubuntu 26.04.1 ships 10.2p1) do not. If it is empty, you are stuck with classical keys for now — upgrade OpenSSH or proceed to Step 4's fallbacks.

Also check the **service** side: as of this writing GitHub does not accept ML-DSA SSH keys (the format is still an IETF draft, `draft-sfluhrer-ssh-mldsa`). If your target service supports `mldsa44-ed25519`, use it; otherwise fall back.

## Step 4: Generate the replacement key

Preferred (when both ends support it):

```bash
ssh-keygen -t mldsa44-ed25519 -C 'comment'
```

Fallback — P-384 ECDSA (avoids the 256-bit curve family):

```bash
ssh-keygen -t ecdsa -b 384 -C 'comment' -a 100
```

**Pitfall with hardware keys:** if you generate with `-sk`, verify the resulting key actually uses P-384. OpenSSH ignores `-b` for fixed-length key types — from the manpage: *"ECDSA-SK, Ed25519 and Ed25519-SK keys have a fixed length and the -b flag will be ignored."* A hardware-key ECDSA may silently come out as P-256.

**Pitfall with password managers:** Bitwarden currently supports only ED25519 and RSA SSH keys, not ECDSA or ML-DSA. If your workflow requires storing the key in a password manager, an RSA-4096 key is a decent stop-gap until both the manager and your services support quantum-safe types.

## Step 5: Register, test, then decommission the old key

1. Register the new public key with each service (GitHub, GitLab, VPS, …).
2. Test authentication to every target while the old key is still registered.
3. Store the new private key in your password manager and remove the file from disk — a private SSH key on a filesystem is an avoidable risk surface.
4. Only after everything works: unregister the old key from all services, remove it from `ssh-agent` (`ssh-add -D` or per-key removal), and delete the key files.

## Decision summary

| Situation | Action |
| --- | --- |
| OpenSSH ≥ 10.6 **and** service accepts ML-DSA | `ssh-keygen -t mldsa44-ed25519` |
| Service does not accept ML-DSA yet | `ssh-keygen -t ecdsa -b 384` (or RSA-4096 stop-gap) |
| Hardware key (`-sk`) | Verify curve after generation; `-b` is ignored for SK types |
| Password-manager storage required | Check supported types first (Bitwarden: ED25519, RSA only) |
| PGP key on 256-bit curve / ED25519 | Regenerate with ML-KEM/ML-DSA-capable GnuPG when available; RSA-4096 is acceptable short-term |

## References

- [Seth Larson: How to find and upgrade SSH and PGP keys using P-256, ED25519, and Curve25519](https://sethmlarson.dev/how-to-find-and-upgrade-256-bit-curve-keys) — original source
- [Google Security Blog: keeping HTTPS connections safe in Chrome (P-256 CA certificate deprecation)](https://blog.google/security/keeping-https-connections-safe-in-chrome/)
- [IETF draft-sfluhrer-ssh-mldsa: SSH ML-DSA key format](https://datatracker.ietf.org/doc/draft-sfluhrer-ssh-mldsa/)
- [GitHub Community Discussion: ML-DSA SSH key support](https://github.com/orgs/community/discussions/214623)
- Related KB note: [OpenSSH post-quantum KEX migration](../../../explanations/securityprivacy/ssh/explanation-openssh-post-quantum-kex-migration.md)
