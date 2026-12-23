---
title: 'Unofficial My Dacia API: Gigya Authentication and Read-Only CLI'
diataxis: Explanation
domain: api-design
topic: request-authentication
source: HackerNews
source_url: https://github.com/AdamBoulton/dacia-api
date: 2026-12-22
keywords:
- knowledge-base
- request-authentication
- api-design
- explanations
---
# Unofficial My Dacia API: Gigya Authentication and Read-Only CLI

The `AdamBoulton/dacia-api` repository documents an unofficial API used by the My Dacia Android app and provides a zero-dependency Python CLI. It is not affiliated with Dacia or Renault. The repository's read-path notes are more mature than its write-path notes: state reads were verified, while actions such as HVAC start and charge start were explicitly untested.

![Unofficial Dacia API authentication flow](dacia-api-auth-flow.svg)

## Authentication flow

The repository describes this sequence:

1. Log in through Gigya with the account email and password.
2. Complete email-based two-factor authentication through `accounts.tfa.*`.
3. Exchange the authenticated session for a JWT with `accounts.getJWT`.
4. Send the API request with an `apikey` header and `x-gigya-id_token: <JWT>`.

The repository reports that using `Authorization: Bearer <JWT>` instead receives a `401`. Treat that as a property of this unofficial integration, not as general Gigya behavior.

The authentication notes also distinguish common failures: `403042` is a generic bad-credentials response, `403101` means TFA verification is pending, and `403120` indicates a temporary lockout after repeated bad attempts (approximately 5–6 minutes in the notes). Initial TFA setup requires the `gmid` and `ucid` device cookies, and `accounts.getJWT` requests a 900-second token. The CLI caches that token atomically; its `logout` command clears the cached JWT while retaining device cookies. Avoid repeated login attempts when a lockout is active.

## Read-only CLI

The CLI uses only the Python standard library and requires Python 3.10 or newer.

```bash
export DACIA_EMAIL='you@example.com'
export DACIA_PASSWORD='...'
python src/dacia_api.py login
python src/dacia_api.py state
python src/dacia_api.py get '/commerce/v1/accounts/<id>/vehicles?country=gb'
```

`login` performs the interactive email-code step. `state` prints a read-only telemetry summary. The generic `get` command is useful for inspecting verified read endpoints, but it should not be treated as permission to invoke undocumented writes.

The repository caches device IDs, account ID, and VIN in `~/.config/dacia-api/device.json` with mode `600`; it says the password is not stored there. Keep that file and any real tokens out of commits and logs. Its auth notes specify a 900-second (15-minute) JWT lifetime and automatic refresh within 60 seconds of expiry. Both `apikey` and `x-gigya-id_token` are required; adding an `Authorization: Bearer` header causes the repository's reported `401`.

## Endpoint and safety caveats

The repository includes 96 path templates extracted from the APK, plus verified read endpoints such as battery status, cockpit, location, HVAC status, charges, and vehicle details. It also records model-specific failures: some charge-mode and charging-schedule calls returned `403`, while lock status and several other paths returned `404` on the tested Dacia Spring.

These results are not a stable public API contract. Use the integration only on your own account and vehicle, respect the provider's terms, and do not assume that an endpoint present in the APK is supported or safe to call. Start with read-only operations and review any write action separately.

## References

- [Repository: AdamBoulton/dacia-api](https://github.com/AdamBoulton/dacia-api)
- [Authentication notes](https://github.com/AdamBoulton/dacia-api/blob/main/docs/auth.md)
- [Verified endpoint notes](https://github.com/AdamBoulton/dacia-api/blob/main/docs/endpoints.md)
- [Endpoint template map](https://github.com/AdamBoulton/dacia-api/blob/main/data/endpoint_templates.txt)
