---
title: Passkeys Are Not a Trap — What Attestation Actually Does, Domain Binding, and
  Why TOTP Is the Regression
diataxis: Explanation
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://scotthelme.co.uk/passkeys-are-not-a-trap/
date: 2026-12-29
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# Passkeys Are Not a Trap — What Attestation Actually Does, Domain Binding, and Why TOTP Is the Regression

A viral post argued that passkeys are a security trap: they are bound to the origin that created them, so they can be stolen and replayed, and "you should have used TOTP instead." Scott Helme's reply (and the evidence he assembles) shows the claim inverts the actual threat model. This note explains what passkey attestation does and does *not* do, why the origin binding is a feature against the right threat, and where the real trade-offs are.

## What the "trap" argument actually says

The argument runs roughly: a passkey is bound to the domain that created it; therefore if an attacker gets a copy of the passkey (e.g. via a compromised device or a malicious app), they can use it on that same domain, so passkeys are no better than a secret that can be replayed — and a TOTP code, being short-lived, would have been safer.

Three things are wrong with this, in increasing order.

## What attestation actually is (and is not)

When a passkey is created, the authenticator (platform device or security key) can provide **attestation**: a signed statement about the authenticator, or a `none` attestation with no provenance proof. Where present, the **AAGUID** identifies the authenticator model (attestation GUID), and the server can inspect attestation data; it does not by itself prove that the endpoint is clean or that the credential is origin-bound.

The critical properties:

- Attestation is **a property of the authenticator, not of the origin**. It can provide information about the authenticator model/provenance, not *where the key can be used*. The "bound to the domain" part of the viral claim conflates two different bindings:
  - **Origin/RP scoping** (not the `credentialId` itself): WebAuthn scopes the credential key pair to a relying-party `rpId`, and the user agent/authenticator enforce origin scoping. This stops a credential from being used on an unrelated site, unlike a password.
  - **Attestation**: the metadata about the authenticator's class/provenance. It is evidence you can use in risk decisions, not a portability restriction or proof of endpoint integrity.
- Attestation is **optional and often absent**: consumer/synced platform passkeys commonly return `none`, which provides no authenticator provenance. Where attestation is present, the AAGUID identifies the authenticator model; attestation formats may use a vendor certificate or self-attestation. It does not prove the OS, browser, extensions, firmware, or origin, so a risk system must not depend on strong attestation being present.
- The AAGUID is **not a security boundary**. It is a hint about authenticator model, not proof of device integrity or origin. The cryptographic protection is in the private key remaining with the authenticator and the challenge-response protocol; the client may also replace identifying attestation data for privacy.

## Why the origin binding is the feature, not the trap

The replay argument — "a stolen passkey can be replayed on the same domain" — is true, but it is a *weaker* threat than the alternatives:

- **Against phishing**: the authenticator matches the request's origin/RP ID against the stored credential; a lookalike site (`exampl3.com`) does not receive an assertion for an `example.com` credential. TOTP codes are different: on a convincing fake page the user may type a six-digit code into the attacker's box, and the code is not origin-bound.
- **Against keyloggers**: a passkey never appears on screen and is never entered, so there is no secret for a keylogger to capture.
- **The honest residual risk** — a compromised *device* (malware that controls the authenticator directly) — exists for TOTP stored on the same device too, and for passwords in the same browser. It is not unique to passkeys, and it is a device-security problem, not a protocol problem.

So the correct comparison is: passkeys are resistant to the *common* attack paths (phishing, credential stuffing, keylogging) precisely because of the binding the viral post calls a trap, at the cost of a device-compromise residual risk that the alternatives share.

## Where the real trade-offs are

- **Recovery is the weak end.** A lost device with a platform-only passkey can be a lockout if you have no backup passkey on another device or no fallback factor. The mitigation is design-level: always register a second passkey on a different device, and keep one out-of-band fallback. This is a process cost, not a protocol flaw — and it is the same cost as any multi-factor recovery design.
- **Attestation strength varies by platform and mode.** If your risk model needs to distinguish "device I own" from "unknown authenticator", treat "no attestation" as the default case, not the exception, and use AAGUID as a signal, never a gate.
- **Sync (platform passkeys via cloud sync) extends the trust boundary** to the sync provider. Some organisations restrict platform passkeys for exactly this reason; FIDO2 security keys sidestep it. The choice is a policy decision with a real, bounded cost — still smaller than phishing exposure.
- **TOTP is not an origin-bound fallback.** TOTP proves knowledge of a shared code, not possession of a private key scoped to the site. The code can be relayed by a phishing kit in real time, and it reveals nothing about where it was generated. Replacing passkeys with TOTP to "avoid the trap" trades a phishing-resistant credential for a phishing-capturable factor.

## Key takeaways

- **RP/origin scoping is the feature**: it makes passkeys phishing-resistant and prevents use on unrelated origins, the exact opposite of the viral claim's framing.
- **Attestation can indicate authenticator model/provenance, not origin** — and it is often `none`, so risk systems must treat "no attestation" as normal.
- **The residual risk is device compromise**, which TOTP and passwords share; it is not a passkey-specific trap.
- **The real design work is recovery and policy**: second passkey on another device, out-of-band fallback, and an explicit stance on sync vs. hardware keys.
- **TOTP as "safer" inverts the threat model**: it is not origin-bound and can be relayed by a phishing kit.

## Related notes

- `security-privacy/web-security/explanation-browser-fingerprinting-techniques.md` — adjacent browser-security context
- `security-privacy/ai-agent-security/explanation-enterprise-ai-data-security-patterns.md`

## References

- [Scott Helme, "Passkeys Are Not a Trap"](https://scotthelme.co.uk/passkeys-are-not-a-trap/) (2026-10-14)
- [W3C WebAuthn Level 2 specification](https://www.w3.org/TR/webauthn-2/) — terminology, RP ID/origin scoping, credential IDs, and attestation
- [FIDO Passkey Central — Passkey Security](https://www.passkeycentral.org/introduction-to-passkeys/passkey-security) — phishing resistance and the limits of attestation
