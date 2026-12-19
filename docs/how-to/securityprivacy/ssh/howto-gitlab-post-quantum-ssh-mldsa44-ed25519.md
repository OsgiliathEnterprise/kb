---
title: Enable Post-Quantum SSH on GitLab.com with ML-DSA-44 Hybrid Keys (OpenSSH 10.6+)
diataxis: How-to Guide
domain: security-privacy
topic: ssh
source: HackerNews
source_url: https://about.gitlab.com/blog/gitlabcom-now-supports-post-quantum-ssh/
date: 2026-12-19
keywords:
- knowledge-base
- ssh
- security-privacy
- how-to
---
# Enable Post-Quantum SSH on GitLab.com with ML-DSA-44 Hybrid Keys

As of December 2026, **GitLab.com supports post-quantum SSH end to end** (GitLab 19.7 added `ssh-mldsa44-ed25519` keys on all tiers: .com, Self-Managed, Dedicated). With **OpenSSH 10.6+**, all three public-key components of the Git-over-SSH connection can be hybrid post-quantum — closing the "record the public key now, break the private key later" hole (public keys are trivially harvestable from `https://gitlab.com/<username>.keys`). The NSA's December 2026 advisory explicitly tells organizations to inventory SSH usage and migrate off RSA/ECDSA/Ed25519.

## The three cryptographic parts of the connection

| Part | Protects | Post-quantum algorithm | Hybrid pairing |
|---|---|---|---|
| Key exchange | Session secrecy vs. record-now-decrypt-later | `mlkem768x25519-sha256` | ML-KEM + X25519 |
| Host key | Proves you reach the real GitLab.com | `ssh-mldsa44-ed25519` | ML-DSA + Ed25519 |
| Your user key | Proves you are you | `ssh-mldsa44-ed25519` | ML-DSA + Ed25519 |

Each is a **hybrid**: an attacker must break *both* algorithms, so a future flaw in the new algorithm doesn't strand you. Key exchange is likely already PQ — OpenSSH 10.0+ selects `mlkem768x25519-sha256` by default. The work is on host key and user key.

## Steps

### 1. Check your OpenSSH version

```bash
ssh -V   # need OpenSSH 10.6 or later
```

**macOS**: the built-in OpenSSH is too old. Version 10.5 produces keys in an older experimental wire format (`ssh-mldsa44-ed25519@openssh.com`) that **GitLab rejects**. Install Homebrew OpenSSH and front-load it in `PATH`:

```bash
brew install openssh
echo 'export PATH="$(brew --prefix openssh)/bin:$PATH"' >> ~/.zshrc
exec zsh
ssh -V
```

This only affects your shell — apps invoking `/usr/bin/ssh` directly still use the old build. **Linux**: several current distro releases don't ship 10.6 yet; use a newer distro package.

### 2. Generate the post-quantum key

```bash
ssh-keygen -t mldsa44-ed25519 -C "your_email@example.com"
# default file: ~/.ssh/id_mldsa44_ed25519 ; set a passphrase
```

The public key is ~**1,800 characters** (vs. ~70 for Ed25519) — that's normal, not corruption.

### 3. Add the key to GitLab

1. Copy it: `pbcopy < ~/.ssh/id_mldsa44_ed25519.pub` (macOS) or open the file on Linux.
2. GitLab.com → avatar → **Edit profile** → **SSH Keys** → **Add new key** → paste → **Add key**.
3. **Keep your existing classical key** until the new one is confirmed working.

PQ keys work for push/pull, [signed commits](https://docs.gitlab.com/user/project/repository/signed_commits/ssh/), and (Premium/Ultimate) SSH certificate authority keys for groups.

### 4. Trust the post-quantum host key

Your `known_hosts` likely only has the old GitLab host key. Fetch the new one and **verify the fingerprint against the [official docs](https://docs.gitlab.com/user/gitlab_com/#ssh-host-keys-fingerprints)** before trusting it:

```bash
ssh-keyscan -t ssh-mldsa44-ed25519 gitlab.com | ssh-keygen -lf -
# Must show:
# 512 SHA256:GPQejtZppT30ZIAkUg/zDhPJ8CDF7Zrn7bBE0EJO+co gitlab.com (MLDSA44-ED25519)

ssh-keyscan -t ssh-mldsa44-ed25519 gitlab.com >> ~/.ssh/known_hosts
```

### 5. Prefer PQ algorithms in `~/.ssh/config`

OpenSSH still *picks* classical algorithms by default. Put this block **above any `Host *` block** (SSH uses the first match per setting):

```
Host gitlab.com
  IdentityFile ~/.ssh/id_mldsa44_ed25519
  HostKeyAlgorithms ^ssh-mldsa44-ed25519
  KexAlgorithms ^mlkem768x25519-sha256
```

The `^` prefix prepends the algorithm to the preference list while keeping the others as fallbacks — a safe rollout pattern.

### 6. Verify all three parts are post-quantum

```bash
ssh -v -T git@gitlab.com 2>&1 | grep -E 'kex: algorithm|host key algorithm|Offering|Welcome'
```

Expected (all three PQ + successful auth):

```
debug1: kex: algorithm: mlkem768x25519-sha256
debug1: kex: host key algorithm: ssh-mldsa44-ed25519
debug1: Offering public key: ~/.ssh/id_mldsa44_ed25519 MLDSA44-ED25519 SHA256:...
Welcome to GitLab, @you!
```

## Self-Managed / Dedicated notes

- GitLab 19.7 accepts `ssh-mldsa44-ed25519` user keys **by default**; admins gate the key type via [SSH key restriction settings](https://docs.gitlab.com/security/ssh_keys_restrictions/).
- The SSH server must support the type: `gitlab-sshd` from GitLab 19.7+, or system OpenSSH 10.6+.
- The key type is **not available in FIPS mode**.

## Gotchas

- **10.5 macOS keys silently unusable**: the `@openssh.com` experimental suffix is rejected by GitLab — always regenerate with 10.6+.
- The old classical key stays in `known_hosts`; if the PQ host key fingerprint is absent from official docs or mismatched, **stop** — that's a host-key-swap red flag.
- Key size: 1,800-char public keys can break naive scripts/UIs that truncate keys.

## References

- GitLab blog original: [GitLab.com now supports post-quantum SSH keys](https://about.gitlab.com/blog/gitlabcom-now-supports-post-quantum-ssh/)
- GitLab 19.7 release notes: [Post-quantum SSH keys](https://docs.gitlab.com/releases/19/gitlab-19-7-released/#post-quantum-ssh-keys)
- NSA December 2026 PQC transition advisory: [nsa.gov press release](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
- Related in this KB: [OpenSSH PQ key exchange migration](../../../explanations/securityprivacy/ssh/explanation-openssh-post-quantum-kex-migration.md), [Upgrade SSH/PGP keys to P256/Ed25519 post-quantum](howto-upgrade-ssh-pgp-keys-p256-ed25519-post-quantum.md), [NSSA PQC immediate-transition advisory](../../../explanations/securityprivacy/quantumcryptography/explanation-nssa-pqc-immediate-transition-advisory-dec2026.md)
