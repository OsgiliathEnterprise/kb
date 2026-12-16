---
title: Fixing Google Sign-In ApiException 10 (DEVELOPER_ERROR) by Replacing the SDK
  with Native AccountManager
diataxis: How-to Guide
domain: programming
topic: android
source: DEV.to Tech News
source_url: https://dev.to/devanshu_patil/i-fixed-google-sign-in-error-10-by-throwing-away-the-google-sign-in-sdk-1j39
date: 2026-12-16
keywords:
- knowledge-base
- android
- programming
- how-to
---
# Fixing Google Sign-In Error 10 with Native AccountManager

`ApiException: 10` (`DEVELOPER_ERROR`) from the Google Sign-In SDK is famously unhelpful: it fails with no explanation of *which* configuration is wrong. This note covers (a) the four actual root causes to check, and (b) the architectural fix — bypassing `GoogleSignInClient` entirely with Android's native `AccountManager` when you only need an OAuth2 bearer token.

## Step 1 — Diagnose the four usual root causes

Before ripping anything out, verify these in Google Cloud Console:

1. **SHA-1 fingerprint mismatch.** You must register **both** fingerprints:
   - the **local debug keystore** SHA-1 (`keytool -list -v -keystore ~/.android/debug.keystore`), and
   - the **Google Play App Signing** SHA-1 — Play App Signing replaces your upload key with a separate Google release key, so your release certificate may not be registered at all.
2. **Package name mismatch** between `applicationId` and the OAuth client config.
3. **Wrong OAuth2 client type** — the client must be an **Android** client with the exact package name, not a Web client (a Web client ID is only needed additionally if you verify ID tokens server-side).
4. **Missing OAuth scope** — the scope (e.g. `drive.appdata`) must be added in Cloud Console and present on the consent screen.

## Step 2 — Replace GoogleSignInClient with native AccountManager

For the common case — *you only need an OAuth2 bearer token for a Google REST API* (e.g. Drive `appDataFolder`) — the Google Play Services Sign-In SDK is unnecessary. Android has shipped a native identity framework since **API level 5: `AccountManager`**.

The three-call pattern:

```java
// 1. System account picker — OS-native dialog, no third-party SDK activity
Intent intent = AccountManager.newChooseAccountIntent(
        null, null,
        new String[]{"com.google"},
        null, null, null, null);

// 2. Direct token retrieval from the Play services system daemon
String accountName = /* selected account */;
String token = GoogleAuthUtil.getToken(context, accountName,
        "oauth2:https://www.googleapis.com/auth/drive.appdata");

// 3. Refresh loop: on HTTP 401, purge the cached token; next getToken() fetches a fresh one
GoogleAuthUtil.clearToken(context, expiredToken);
```

## Why the native path is more robust

| Problem with `GoogleSignInClient` | Native `AccountManager` behavior |
| --- | --- |
| Opaque `ApiException: 10` on any config drift | Certificate/config errors surface as **clear system dialogs** from the OS account manager |
| ~8 MB of SDK bloat plus transitive dependencies | Entire Google Sign-In client library stripped from the APK |
| Lifecycle crashes when an activity recreates (screen rotation) during the sign-in flow | No SDK-hosted activities → **zero configuration-change crashes** |
| Manual token plumbing still needed for REST calls | `getToken`/`clearToken` give a clean acquire-and-refresh loop |

## When this trade is wrong

The native pattern gives you a **bearer token**, not a Google user session. If you need Google Identity services beyond a token (server-side ID-token verification flows, Credential Manager-based sign-in UX, Account Linking), stay on the modern supported path (Credential Manager) rather than removing Play Services wholesale. The trade is strongest for offline-first apps that just need scoped access to one Google REST API.

## References

- [I Fixed Google Sign-In Error 10 by Throwing Away the Google Sign-In SDK — DEV.to (2026-12-16)](https://dev.to/devanshu_patil/i-fixed-google-sign-in-error-10-by-throwing-away-the-google-sign-in-sdk-1j39)
- [Android AccountManager documentation](https://developer.android.com/reference/android/accounts/AccountManager)
- [GoogleAuthUtil (Play Services Identity)](https://developers.google.com/android/reference/com/google/android/gms/auth/GoogleAuthUtil)
