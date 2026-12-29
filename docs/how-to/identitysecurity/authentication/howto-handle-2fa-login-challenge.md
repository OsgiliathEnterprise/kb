---
title: Handle a successful password check that returns a 2FA challenge
diataxis: How-to Guide
domain: identity-security
topic: authentication
source: DEV.to Tech News
source_url: https://dev.to/wowsql/the-password-was-correct-so-why-did-login-return-no-session-1067
date: '2026-12-29'
keywords:
- knowledge-base
- authentication
- identity-security
- how-to
---
# Handle a successful password check that returns a 2FA challenge

A password check is only the first authentication step. When TOTP is enabled, the login response can contain `requires_2fa: true` and a short-lived `pending_token` instead of an access token and refresh token. In the WoWSQL Python SDK 3.10.0, this is represented by `login.requires_2fa` and `login.session = None`.

Do not mark the user signed in or create an application session until the second-factor verification succeeds.

## 1. Branch on the login response

```python
login = auth.sign_in(email=email, password=password)

if login.requires_2fa:
    # The password succeeded, but authentication is not complete.
    done = auth.verify_two_factor_login(
        login.pending_token,
        code=entered_authenticator_code,
    )
    session = done.session
else:
    session = login.session
```

The SDK method calls the `POST /auth/v1/2fa/verify-login` endpoint. It accepts either an authenticator code or a backup code. The pending token identifies the sign-in attempt; it is not a user bearer token for managing 2FA settings.

The official SDK documentation confirms the challenge flow and the short-lived pending token. The source article also describes an `/api/auth` gateway prefix; using the pinned SDK avoids depending on which equivalent HTTP prefix a deployment exposes.

## 2. Enroll TOTP only for a signed-in user

The SDK 3.10.0 flow is:

```python
setup = auth.setup_totp()                 # POST /auth/v1/2fa/setup-totp
# Show setup["qr_code_url"] or setup["otpauth_uri"]
enabled = auth.enable_totp("123456")      # POST /auth/v1/2fa/verify-and-enable
backup_codes = enabled["backup_codes"]    # shown once
```

Setup and enablement require the user's own session. The anon API key identifies the project; it does not replace the user access token for these management calls.

Show backup or recovery codes only to the authenticated user. Each backup code is single-use, and the enable or rotate response is the only time the full list is returned. Do not write codes to logs or store them in plaintext.

## 3. Handle lost phones and recovery codes

```python
# Sign in with one backup code first.
done = auth.verify_two_factor_login(
    login.pending_token,
    backup_code=one_backup_code,
)

# A current authenticator code is required to rotate recovery codes.
rotated = auth.regenerate_recovery_codes("123456")

# A backup code can be used to disable 2FA, then enroll again.
auth.disable_totp(backup_code=another_backup_code)
```

Rotation replaces all existing backup codes and requires a current authenticator code; a backup code alone cannot perform the rotation. Old codes stop working after rotation.

## 4. Handle verification failures without looping blindly

The source article reports these response classes:

- `400`: invalid verification code; ask for another code or restart a simple flow.
- `401`: expired or invalid pending token; return to the password step.
- `429`: too many verification attempts; back off rather than retrying immediately.

Do not automatically retry verification without backoff. Keep each user's authentication client and token state separate on a server, and clear sessions on logout.

## References

- [Original DEV.to walkthrough — Why a correct password can return no session](https://dev.to/wowsql/the-password-was-correct-so-why-did-login-return-no-session-1067)
- [Official WoWSQL Python SDK documentation — Two-Factor Authentication](https://wowsql.com/docs/client-sdk/python-sdk)
