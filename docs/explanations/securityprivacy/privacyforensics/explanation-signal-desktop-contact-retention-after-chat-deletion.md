---
title: 'Signal Desktop Keeps Contact Identities After Chat Deletion: Local Database
  Residue and Relink Restore'
diataxis: Explanation
domain: security-privacy
topic: privacy-forensics
source: HackerNews
source_url: https://resident.ngo/lab/writeups/signals-of-contact-what-signal-desktop-keeps-after-you-delete-a-chat/
date: 2026-12-22
keywords:
- knowledge-base
- privacy-forensics
- security-privacy
- explanations
---
# Signal Desktop keeps contact identities after chat deletion

RESIDENT.NGO Threat Lab reproduced (clean-device test, Signal Desktop 8.32.0, macOS) that **deleting a chat removes the message records but leaves the contact's identifying information in the local `db.sqlite`** — profile name, locally assigned nickname, stable Signal account identifier (ACI/`serviceId`), and cryptographic records tied to the account. Worse, because the record keeps its **Storage Service** fields, **relinking Signal Desktop restores the deleted contact's data** from the encrypted cross-device contact store.

This is not an E2EE break: messages stay confidential. It is a **local forensic residue** problem that matters for activists, journalists and HRDs facing device searches or border crossings, where *who you contacted* — not *what you said* — is the risk.

![Deleting a chat clears messages but identity fields survive; relinking restores them via Storage Service](signal-deleted-chat-retention.svg)

## What survives chat deletion

A forensic audit of the Desktop profile's SQLite database (via [signalbackup-tools](https://github.com/bemusement/signalbackup-tools)) shows the `conversations` row for the deleted chat remains with:

| Field | State after deletion | Forensic value |
|---|---|---|
| `profileFullName` / `profileName` | retained | Contact-chosen display name |
| `json → nicknameGivenName` | retained | **Owner-assigned** nickname (what *you* believed the contact was) |
| `serviceId` (ACI) | retained | Stable account identifier — cross-referenceable with records from other devices |
| `active_at` | set to `NULL` | Only signal that the chat was "ended" |
| `profileLastFetchedAt` | retained (updated at deletion time) | Can place the chat near a border crossing or seizure |
| `storageID`, `storageVersion`, `needsStorageServiceSync` | retained | Record still lives in the synced Storage Service contact set |
| `identityKeys` row | retained (with `timestamp`) | When the device first stored the account's key |
| `sessions` records | retained (protocol session blobs) | Axolotr session state per device |
| `e164` | `NULL` in this test | Phone number was **not** revealed |
| `messagesDeleted: true` | set in row JSON | UI deletion flag |
| live message rows | **removed** | No message content recovered |

Key detail: the timestamps are *not* message timestamps — they cannot prove when the first/last message was exchanged — but the identity-key date plus profile-fetch time can build a **contact-timeline** for an examiner.

## Reproduction method (what makes this credible)

1. Fresh Signal account, phone and Mac that never had Signal installed (rules out backup/migration residue and stale-version bugs).
2. Exchange messages with two test contacts (one in a shared group, one not), then delete each individual chat.
3. Delete performed in Signal Desktop 8.32.0 (production, macOS, Apple silicon); confirm chat gone from UI and phone contact list.
4. Quit Signal, copy `db.sqlite`, audit with `signalbackup-tools --rundtsqlquery` / `--rundtprettysqlquery` against `conversations`, `identityKeys`, `sessions`, `messages`.

Sample audit query (run on a working copy, Signal fully quit):

```bash
signalbackup-tools db.sqlite KEY --rundtprettysqlquery \
  "SELECT id, type, name, profileFullName, profileName, e164, serviceId, active_at
   FROM conversations ORDER BY active_at DESC"
```

A chat deleted at 09:07 UTC showed `active_at` flipping from a millisecond epoch to `NULL` while `serviceId`, names and Storage Service fields stayed unchanged.

## Mitigation for device-search threat models

Deleting individual chats is **not** a reliable identity-removal operation. Until a verified selective-purge exists:

1. Quit Signal Desktop completely.
2. Delete the **entire application-data folder** (not just `db.sqlite`):

| OS | Path |
|---|---|
| Windows | `%APPDATA%\Signal` |
| macOS | `~/Library/Application Support/Signal` |
| Linux | `~/.config/Signal` |

(Or Settings → General → Delete Data.) Signal's official support documentation clarifies that deleting Signal Desktop data removes local data from that computer but **does not delete the Signal account**; the account remains active on the phone and other linked devices.

3. **Do not relink Signal Desktop until after the border crossing / search** — relinking re-syncs the Storage Service contact set and restored the deleted contact in the lab test. Restoring from a backup can also re-introduce records.
4. Caveats: neither method touches old backups, snapshots or deleted-but-untrimmed storage; findings were verified on macOS only (Windows/Linux runtime not tested); mobile apps out of scope; the real-world retention lifetime of these rows is unknown.

## Context: a pattern of deletion gaps

This is the third public report of Signal clients not deleting what the UI claims:

- **Harry Sintonen (May 2026)**: macOS Signal Desktop failed to delete message data after in-app deletion.
- **Montréal Counter-information (July 2026)**: deleted private chats left names, ACIs, nicknames and profile metadata.
- **Signal Community forum (Sept 2026)**: group/contact data not actually deleted; a Signal dev noted a contact record alone doesn't prove direct contact.

The RESIDENT.NGO test adds the **clean-device reproduction** and the **Storage Service relink-restore** confirmation. Signal had not responded as of the report's 23 Oct 2026 publication. Related KB notes: [[howto-suspect-host-triage-order-rfc3227]] (why local artifacts are the source of truth), [[explanation-where-defensive-data-lives]].

## Design lesson (for anyone building "delete" in synced apps)

Deletion in a client-server-synced app is a **distributed operation with three distinct surfaces**: local storage, the sync-service record, and every other linked device's copy. A UI "delete" that only clears the message table while the identity record stays in the sync set will resurrect on the next enrolment. Any delete feature needs an explicit answer to: *where else does this data live, and who deletes those copies?*

## References

- [Signals of Contact: What Signal Desktop Keeps After You Delete a Chat — RESIDENT.NGO Threat Lab](https://resident.ngo/lab/writeups/signals-of-contact-what-signal-desktop-keeps-after-you-delete-a-chat/)
- [Signal Desktop v8.32.0 database schema — GitHub](https://github.com/signalapp/Signal-Desktop/blob/v8.32.0/DATABASE_SCHEMA.md)
- [Signal macOS Desktop App Doesn't Actually Delete Messages — Privacy Guides](https://www.privacyguides.org/news/2026-05-29/signal-macos-desktop-app-doesnt-actually-delete-messages-when-it-should/)
- [Signal Problems — Montréal Counter-information](https://mtlcounterinfo.org/signal-problems/)
- [Privacy issue: Group and contact data isn’t actually deleted — Signal Community](https://community.signalusers.org/t/privacy-issue-group-and-contact-data-isnt-actually-deleted/76519)
- [Delete Account — Delete Signal Desktop data — Signal Support](https://support.signal.org/hc/en-us/articles/360007061192-Delete-Account)
- [signalbackup-tools — GitHub](https://github.com/bemusement/signalbackup-tools)
