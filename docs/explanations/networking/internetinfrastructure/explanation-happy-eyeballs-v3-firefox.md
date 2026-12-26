---
title: 'Happy Eyeballs v3 in Firefox: sans-I/O connection racing and telemetry'
diataxis: Explanation
domain: networking
topic: internet-infrastructure
source: HackerNews
source_url: https://datatracker.ietf.org/meeting/125/materials/slides-125-happy-hev3-in-firefox-00
date: '2026-12-26'
keywords:
- knowledge-base
- internet-infrastructure
- networking
- explanations
---
# Happy Eyeballs v3 in Firefox: sans-I/O connection racing and telemetry

Happy Eyeballs v3 (HEv3) reduces the delay before a user sees a web page by racing address families and protocol candidates instead of waiting for one path to finish. Firefox's implementation is a standalone Rust state machine: the caller supplies I/O and time, while the library returns deterministic actions such as sending a DNS query or opening a connection.

## What the implementation does

The Firefox slides describe this sequence:

1. Request DNS HTTPS records, AAAA records, and A records.
2. Wait for the preferred family or HTTPS record for a configurable resolution delay.
3. Start connection attempts and stagger later attempts with a connection-attempt delay.
4. Use the first successful attempt and cancel the others.

The reusable `mozilla/happy-eyeballs` library is deliberately sans-I/O and has no dependency on Firefox. That makes the algorithm testable with ordinary unit tests: feed an event, assert the next action, and advance time explicitly.

## Status and concrete Firefox details

The IETF 125 source said the feature was in Firefox Nightly but disabled by default. The later IETF 126 update says it was **enabled by default in Firefox Nightly** by then. The IETF 127 update (16 November 2026) reports **50% Firefox Release rollout** and a Firefox 160 A/B experiment with 5% HEv3 and 5% control; MDN's Firefox 155 developer notes also list support on some platforms. The preference to check is:

```text
network.http.happy_eyeballs_enabled=true
```

The later updates report these timing choices:

- Resolution delay: **25 ms** in Firefox and the IETF 127 draft update (IETF 126 had described Firefox's 25 ms versus the then-draft 50 ms).
- Connection attempt delay: **50 ms base with ×2 backoff** in Firefox and the IETF 127 draft update (IETF 126 had described a flat 250 ms draft default).

Firefox telemetry in the IETF 126 update reported a median successful end-to-end time of **74 ms** and a P95 of **603 ms**. It also reported that **84%** of connections won on the first attempt and **87%** needed only one attempt. These are Firefox telemetry observations, not universal network guarantees.

HTTPS DNS records can carry `alpn=h3`, address hints, and ECH. Publishing an HTTPS record with `alpn="h3"` can let a client use QUIC on the first connection instead of learning about HTTP/3 only through a later `Alt-Svc` response.

![Diagram 1 — explanation-happy-eyeballs-v3-firefox](explanation-happy-eyeballs-v3-firefox-excalidraw-1.svg)

## References

- [IETF 125: Happy Eyeballs v3 in Firefox — original RSS article](https://datatracker.ietf.org/meeting/125/materials/slides-125-happy-hev3-in-firefox-00)
- [IETF 126: Happy Eyeballs v3 in Firefox — implementation update](https://datatracker.ietf.org/meeting/126/materials/slides-126-happy-update-on-firefox-implementation-00)
- [Mozilla happy-eyeballs Rust library](https://github.com/mozilla/happy-eyeballs)
- [Max Inden: talk and implementation context](https://max-inden.de/talks/happy-eyeballs-v3-in-firefox/)
- [IETF 127: Happy Eyeballs v3 partial rollout report](https://datatracker.ietf.org/meeting/127/materials/slides-127-happy-firefox-partial-rollout-report-00)
- [MDN: Firefox 155 developer release notes](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/155)
