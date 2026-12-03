---
title: 'TON Connect Troubleshooting: 10 Common Errors and Their Fixes'
diataxis: How-to Guide
domain: blockchain-web3
topic: ton-connect
source: DEV.to Tech News
source_url: https://dev.to/ton-adoption/ton-connect-not-working-10-errors-and-fixes-1mf0
date: '2026-12-03'
keywords:
- knowledge-base
- ton-connect
- blockchain-web3
- how-to
---
# TON Connect Troubleshooting: 10 Common Errors and Their Fixes

**Goal:** diagnose and fix "TON Connect not working" failures — bridge timeouts, deep-link misfires, dropped sessions, manifest errors — for both end users and dApp developers.

## Background: the three-component model

Every TON Connect request flows through three independent entities, and each can fail on its own. Fixing the mental model makes the error list fall into place:

1. **dApp** — the site or Telegram mini-app that requests the connection and sends signature requests.
2. **Bridge** — an HTTP relay server that shuttles *encrypted* messages between dApp and wallet. Tonkeeper defaults to `bridge.tonapi.io`; MyTonWallet uses its own; other bridges exist. The bridge signs nothing — it is pure transport, so a down or overloaded bridge breaks connectivity without touching security.
3. **Wallet** — the app that holds the keys, shows the request to the user, and signs the transaction (and, crucially, *broadcasts* it).

Most "TON Connect not working" tickets are not protocol bugs — they are friction where these three components collide with mobile-OS quirks and stale software versions. Version mismatch between dApp, SDK, and wallet; deep-link handler conflicts; and transient bridge issues cover roughly 90% of real-world cases.

![TON Connect three-component failure model](diagram-ton-connect-three-component-failure-model.svg)

## The 10 recurring errors

### Error 1 — Bridge timeout (wallet never receives the request)

- **Symptom:** picker accepted, spinner runs ~60 s, then "Bridge timeout" / "Wallet did not respond".
- **Cause:** bridge is down or overloaded; ISP/firewall blocking the bridge domain or killing long-polling connections; Android's background killer terminated the wallet before the request arrived.
- **Fix:**
  1. Refresh the dApp and retry — timeouts are often one-off.
  2. Open the wallet first, bring it to the foreground, *then* click Connect.
  3. Persistent failures: in Tonkeeper go to Settings → Connected apps → Bridge URL and switch to a backup bridge (e.g. `bridge.tontech.io`). MyTonWallet and Tonhub have similar switchers.

### Error 2 — Deep-link opens the wrong wallet

- **Symptom:** you pick Tonkeeper, but MyTonWallet opens with "Cannot read this connect request" (or vice versa).
- **Cause:** both wallets register a handler for the `ton://` URL scheme; the OS picks one based on install order or saved default. The picker cannot force a specific app.
- **Fix:**
  1. Android: Settings → Apps → Default apps → Opening links → find `ton://` and set your wallet.
  2. iOS has no direct setting — priority goes to the most recently installed app; reinstall in the order you want.
  3. Workaround: use "Connect by QR" from the picker — QR connect bypasses deep-links entirely.

### Error 3 — Wallet missing from the picker

- **Symptom:** your wallet is not listed among Tonkeeper, MyTonWallet, Tonhub, OKX, etc.
- **Cause:** the picker hydrates from a public `wallets-list.json` manifest maintained by the TON Foundation; fresh or niche wallets (and experimental builds/forks) may not be listed yet.
- **Fix:**
  1. Use the "Other wallet" entry and paste the universal connect URL from your wallet's TON Connect screen.
  2. Use QR — any TON Connect–capable wallet can scan it regardless of listing.
  3. Wallet builders: file a PR to `ton-blockchain/wallets-list` with your app metadata; once merged you appear in every picker.

### Error 4 — Session expired ("connect again")

- **Symptom:** the dApp shows Connect Wallet as if you never visited; the session is gone from Active Sessions in the wallet.
- **Cause:** TON Connect allows arbitrary session TTLs; many dApps default to 30–90 days, some to a few hours. After TTL expiry the bridge wipes session data — it cannot be revived. Sessions also die when you reinstall the wallet, import the seed on a new device, or clear browser localStorage.
- **Fix:**
  1. Reconnect — this is normal, not a bug.
  2. If it happens daily, check whether your browser wipes cookies/storage on exit (Brave aggressive privacy, Firefox strict mode).
  3. dApp developers: extend TTL through `@tonconnect/sdk` configuration so casual users are not logged out weekly.

### Error 5 — Manifest URL not accessible

- **Symptom:** wallet shows "Cannot fetch manifest" / "Invalid manifest" instead of a normal request.
- **Cause:** on connect, the wallet downloads the dApp manifest (JSON with name, icon, permissions) from a URL supplied by the dApp. It fails if that URL is unreachable, CORS-blocked, TLS-invalid, local-dev-only, or 404.
- **Fix:**
  1. Users: wait 1–2 minutes and retry — CDN hiccups are common.
  2. Developers: confirm `tonconnect-manifest.json` is served over HTTPS, replies with `Content-Type: application/json`, is CORS-friendly, and contains the required fields `url`, `name`, `iconUrl`. When testing from a phone against a local server, use a dev tunnel (Cloudflared, ngrok).

### Error 6 — Wrong network (connected, but zero balance)

- **Symptom:** connection succeeds and your address appears, but the dApp shows 0 TON while the wallet clearly holds funds.
- **Cause:** usually the wallet is in testnet mode while the dApp expects mainnet (or vice versa). Each wallet has its own network switch. Rarer: a V5R1 vs W5 wallet-contract version mismatch where the dApp parses the address format incorrectly.
- **Fix:**
  1. Confirm the wallet shows Mainnet at the top.
  2. With multi-account wallets, verify the *active* account is the one holding the balance (Tonkeeper shows the connecting account in the connect-screen header).
  3. Developers: read `chain` from the TON Connect response and warn explicitly when a user connects from testnet.

### Error 7 — Outdated SDK / wallet: "Unknown method"

- **Symptom:** after approving the connect, the wallet returns "Unknown method" / "Method not supported"; unhandled exception in the dApp SDK.
- **Cause:** TON Connect is a living protocol — new methods are added over time (`tonProof`, `signData`, extended `sendTransaction` options). If the dApp upgrades `@tonconnect/sdk` but the user's wallet is months out of date, it does not understand the new call.
- **Fix:**
  1. Update the wallet (Tonkeeper 4.7+, MyTonWallet 2024+).
  2. Developers: gate new-method calls behind `connector.wallet.device.features` and fall back to legacy methods when the feature is absent.

### Error 8 — Signature went through, but the transaction is not on-chain

- **Symptom:** you confirmed in the wallet and saw a success toast, yet the explorer shows nothing and the dApp keeps showing "Waiting for confirmation".
- **Cause:** TON Connect returns the signed BOC to the dApp, but it is the *wallet* that broadcasts the transaction — not the bridge. If the wallet's lite-server endpoint is having a bad minute, the transaction sits in the local outbox or fails silently. Another cause: the dApp looks up the transaction by the wrong hash — Tonkeeper and MyTonWallet return a BOC, not a hash; the hash must be computed separately.
- **Fix:**
  1. Check the wallet's Activity view for outgoing transactions with real status.
  2. Paste your address into Tonviewer or Tonscan and look for an outgoing transfer in the last few minutes.
  3. Developers: do not rely solely on the TON Connect response — subscribe to your address via TonAPI WebSocket, or poll Toncenter, to confirm on-chain finality.

### Error 9 — "User rejected the request" when the user did nothing

- **Symptom:** the dApp throws `USER_REJECTED_ERROR` (`-32000` or a specific TonConnectError code) even though the user never tapped Reject — they just switched apps or never got around to confirming.
- **Cause:** the SDK lumps three distinct events into one error: an explicit Reject tap, a 5-minute timeout waiting for signature, and a bridge disconnect mid-request.
- **Fix:**
  1. Users: reopen the wallet, find the pending request (Tonkeeper exposes it under Requests / top bar), confirm again — or re-trigger the button in the dApp.
  2. Developers: distinguish reasons by reading `cause` and timestamps. A `USER_REJECTED_ERROR` with no cause is usually a timeout, not a real reject — show two different messages.

### Error 10 — Telegram mini-app returns with an empty session

- **Symptom:** inside a Telegram mini-app you connect and confirm; the mini-app reopens but the Connect Wallet button is still there as if nothing happened.
- **Cause:** on some Android versions, Telegram WebApp reloads the mini-app context entirely when returning from an external app. If the dApp stores TON Connect state only in memory (not localStorage or Telegram CloudStorage), the reload wipes it. Some builds also fire the resume event in a minimised state.
- **Fix:**
  1. Close and reopen the mini-app — the wallet-side session is still alive; a properly written SDK picks it up.
  2. Mini-app developers: subscribe to `tonConnect.onStatusChange` and persist `wallet.account.address` to Telegram CloudStorage (or your own backend); on re-entry, restore UI from saved state without waiting for a fresh connect.

## Bonus check — phishing clones

If the picker shows a wrong or missing logo, or the connect URL points at an unfamiliar domain, you may have landed on a **phishing clone** of the dApp that serves its own wallets list with a malicious connect URL — seconds after connecting you would receive a signature request for a draining transaction. Verify the dApp URL in the address bar before approving anything; look for lookalike domains (e.g. `tonkeeper-app.com` instead of `tonkeeper.com`). Keep a cold wallet for real funds and a hot wallet for experiments.

## Last-resort checklist (when nothing above matches)

1. Force-quit the wallet and relaunch — fixes roughly 30% of stuck-session cases.
2. Clear the dApp's browser cache for that specific domain (localStorage, cookies, IndexedDB) and reconnect from scratch.
3. Try another wallet on the same dApp: if it works, the first wallet is broken; if not, the dApp is at fault.
4. Try the same wallet on another dApp: if it works, file a ticket against the original dApp; if not, the wallet is at fault.
5. Check versions — TON Connect 2.0 shipped in 2023 and has iterated since; wallets older than mid-2024 risk missing current methods, as does an outdated `@tonconnect/sdk`.

## Developer tip: add a diagnostic screen

If your dApp receives a steady stream of TON Connect complaints, show a diagnostic screen with the SDK version, the selected bridge URL, the last connection status, and the last five errors with timestamps. Users will start sending screenshots that pinpoint the failure instead of vague reports — support load drops fast.

## Key takeaways

- TON Connect is **transport plus handshake**, not magic: dApp, bridge, and wallet fail independently, and each can be checked separately.
- User discipline: keep the wallet current, verify the dApp URL before approving, and check Active Sessions in the wallet first on weird symptoms.
- Developer discipline: parse SDK errors by type, surface human-readable messages, do not depend on state that can disappear (persist sessions), and log all three component versions on every request.

## References

- [TON Connect not working: 10 errors and fixes (original article)](https://dev.to/ton-adoption/ton-connect-not-working-10-errors-and-fixes-1mf0)
- [TON Foundation wallets-list repository](https://github.com/ton-blockchain/wallets-list)
- [TON Connect phishing and session compromise (linked follow-up)](https://ton-adoption.xyz/en/blog/ton-connect-phishing-and-session-compromise-2026/)
