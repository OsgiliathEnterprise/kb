---
title: 'Undertone: Offline Peer-to-Peer Encrypted Messaging Over Near-Ultrasonic Sound
  in the Browser'
diataxis: Explanation
domain: programming
topic: web-realtime
source: HackerNews
source_url: https://github.com/sparkyniner/undertone
date: 2026-12-16
keywords:
- knowledge-base
- web-realtime
- programming
- explanations
---
# Undertone: Offline Encrypted Messaging Through Sound

**Undertone** is an experimental browser app that transmits text messages over **near-ultrasonic acoustic tones** — once the page has loaded, two nearby phones or laptops exchange messages with **no Wi-Fi, no mobile data, no Bluetooth, no app install, and no accounts**. It is a clean, small case study of a delay-tolerant, store-carry-and-forward P2P protocol implemented entirely on commodity browser audio APIs.

## How a message crosses the air

1. **Encode + encrypt.** The sender's text is encrypted to the recipient(s) and handed to an in-browser **acoustic modem** (the repo's `app/` bundles modem, browser interface and test suites). The payload is emitted as audible/near-ultrasonic sound through the normal speaker.
2. **Decode.** A nearby device with the page open and microphone permission records the tones and decodes the packet. Playback completion is reported as *Sent by sound*; *Nearby device confirmed* means **some** nearby device acknowledged it — which may be a relay, not the recipient. Delivery must be confirmed on the recipient's screen.
3. **Store-carry-and-forward relay.** A third device can carry the message without ever being able to read it:

![Undertone relay flow: sealed packets are stored, carried, and forwarded without the relay holding the conversation key](undertone-relay-flow.svg)

The relay needs **no contact, no pairing code, and no copy of the conversation key** — it only holds the encrypted "sealed packet" (visible as a count under *Device storage → Sealed packets*). The packet has a TTL: the relay must physically come within the recipient's acoustic range before it expires. This is classic **delay-tolerant networking** (bundle forwarding) implemented over human-carried phones instead of infrastructure.

## Identity, trust, and the public feed

- **Device key identity.** Each browser stores its own identity (keys, contacts, message history) in site data; clearing site data erases it. Replacing device identity erases contacts, private messages and sealed packets but keeps public posts and settings.
- **In-person verification.** Contacts are paired by comparing a **six-digit code on both screens** in person — a short-authenticated-string (SAS) style out-of-band check, the same trick used by Signal's safety numbers and ZRTP's ZRTPhello, reduced to six digits.
- **Signed public feed.** Public posts are signed with the device key and flood from phone to phone ("epidemic broadcast" — every device reads and re-passes posts). Unknown authors get **limited storage**; the trust controls are *Trust* (keep more of someone's posts, private choice), *Vouch* (public recommendation — devices that trust you keep more of the vouched person's posts, i.e. **transitive trust propagation**), and *Mute* (hide and refuse to carry).
- **Music messages.** An encrypted message can be embedded in a chosen song and shared as a WAV file or played into a microphone — steganographic-ish transport that does **not** relay automatically.
- **Fallback modes.** *Ringtone mode* uses an audible melody when devices struggle with ultrasound; *Measure the range* counts test-signal arrivals at varying distances (bitrate/range are governed by speaker quality, mic filtering, ambient noise, and distance — short messages work best, and some people can hear the carrier).

## Why it matters

Undertone demonstrates three reusable patterns: (1) **audio as an out-of-band channel** when every conventional radio path (Wi-Fi/BT/cellular) is down or hostile — event/airport scenarios (the README's demo message is "Meet at Gate 4"); (2) **confidential relaying** where forwarders gain throughput/reputation but zero plaintext; and (3) a **web-of-trust UX** (trust/vouch/mute with storage quotas as the enforcement lever) instead of a central server. Its honest limits are the limits of acoustic channels: low bitrate, minutes-long pairing, noise sensitivity, and TTL-bounded store-and-forward.

## References

- [sparkyniner/undertone on GitHub](https://github.com/sparkyniner/undertone)
- [Live app](https://sparkyniner.github.io/undertone/)
- [Testing guide (local setup, device trials, simulations)](https://github.com/sparkyniner/undertone/blob/main/docs/TESTING.md)
