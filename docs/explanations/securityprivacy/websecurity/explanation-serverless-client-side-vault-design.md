---
title: Serverless Client-Side Encryption Vault Design — Web Crypto, Weak Key Material,
  and the Drive appdata Scope
diataxis: Explanation
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/codewithfigo/a-vault-with-no-backend-web-crypto-a-6-digit-pin-and-google-drives-appdata-folder-4jn1
date: '2026-12-11'
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# Serverless Client-Side Encryption Vault Design — Web Crypto, Weak Key Material, and the Drive appdata Scope

Anatomy of a *zero-backend* vault app (Asrar Vault): photos, passwords, and files are encrypted **entirely in the browser**; only ciphertext is stored, in the user's own Google Drive. No server, no database, no account except Google's. The value of the case study is its honesty about the one decision that undermines the whole design — and it generalizes to any "end-to-end encrypted, no backend" web app.

## The two questions every zero-backend vault must answer

1. **Where does the key come from?** PBKDF2-SHA256 at 600,000 iterations derives a key from the user's PIN; AES-256-GCM encrypts via the Web Crypto API; a fresh IV per file is stored next to the ciphertext.
2. **Where does the ciphertext go?** Google Drive's `drive.appdata` scope: one hidden per-app folder, invisible in the Drive UI, unreadable by other apps, and its reach disappears when the app's OAuth access is revoked. Chosen over a normal Drive folder because a normal folder is "one accidental share away from being public". Cost: the user cannot browse their own ciphertext — acceptable, since it is useless without the key.

Data path: files are compressed → encrypted in memory → uploaded. Thumbnails decrypt only on view; passwords are one encrypted blob. Nothing plaintext ever leaves the device and the key never leaves memory. A service worker makes the app work offline after first load.

## The critical flaw: KDF strength cannot buy back entropy

A 6-digit PIN has 10⁶ combinations ≈ **20 bits of entropy**. PBKDF2 at 600k iterations makes each guess *expensive*, but anyone who obtains the ciphertext (stolen Drive session, malicious app update) attacks **offline, at their leisure, on hardware the developer does not control**. Expensive ≠ impossible:

> "A 6-digit PIN is a lock on a drawer, not a safe." — strong encryption, weak key material.

This is the classic KDF-vs-entropy confusion: key stretching scales the *cost per guess*, but security is `entropy × cost-per-guess`; against GPU/ASIC clusters, 20 bits is exhaustible regardless of stretching. Usability drove the choice (users will not type a 40-character passphrase on a phone to view a photo) — the honest fix is offering a **longer passphrase as an option**, not hiding behind the word "encrypted".

## What the design does *not* defend against

| Threat | Outcome |
|---|---|
| Offline PIN attack on stolen ciphertext | **The main risk** (20-bit keyspace) |
| Compromised device / keylogger | PIN lost, encryption moot |
| XSS in the app itself | Client-side crypto does not help — malicious script runs in the same origin, with the key in memory |
| Forgotten PIN | No recovery *by design*: the key is derived, not stored, so there is nothing to reset |
| Google account takeover | Attacker can **delete** the appdata folder but cannot **read** it |

The last row is the interesting asymmetry: serverless ciphertext storage gives you availability risk but not confidentiality risk from the storage provider or an account takeover, because the provider only ever sees AES-GCM output.

## Recommended hardening (author's own list, generalized)

1. Passphrase option alongside the low-entropy default, with the entropy trade-off surfaced in the UI.
2. **Argon2** (memory-hard KDF) where the browser supports it — PBKDF2 is the weakest of the modern KDFs at equal cost; WebCrypto offers no Argon2, so use an audited WASM build.
3. Open-source the client: for a privacy app, closed source plus "trust me" is a contradiction — the user cannot audit what runs against their key.

Also note the consent-screen trust problem: `drive.appdata` *sounds* broad to users but is actually narrow; documentation alone does not close that perception gap (see the companion note on verifiable zero-upload claims).

## References

- Original article: [A vault with no backend: Web Crypto, a 6-digit PIN, and Google Drive's appdata folder — DEV.to](https://dev.to/codewithfigo/a-vault-with-no-backend-web-crypto-a-6-digit-pin-and-google-drives-appdata-folder-4jn1)
- App discussed: [Asrar Vault](https://asrar-vault.pages.dev/en)
- Related in vault: `howto-verify-zero-upload-client-only-processing.md` (auditing "client-side only" claims)
- Background: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) (KDF selection: Argon2id > scrypt > PBKDF2)
