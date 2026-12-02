---
title: Fixing Cloudflare Error 522 by Phase — TCP Handshake vs Origin Response Timeouts
diataxis: How-to Guide
domain: cloud-infrastructure
topic: networking
source: DEV.to Tech News
source_url: https://dev.to/thepraticalstack/cloudflare-error-522-connection-timed-out-phase-1-vs-phase-2-fixes-for-your-vps-4lln
date: 2026-12-02
keywords:
- knowledge-base
- networking
- cloud-infrastructure
- how-to
---
# Fixing Cloudflare Error 522 by Phase — TCP Handshake vs Origin Response Timeouts

When a visitor sees **Cloudflare Error 522 (Connection Timed Out)** — or its sibling **Error 521 (Web Server Is Down)** — DNS resolution already worked. The failure happens one step later: Cloudflare's edge proxy could not complete a TCP handshake with your origin VPS, or never received an HTTP response within Cloudflare's timeout windows.

The key insight most guides skip: **522 fires at two different stages, and each stage points to a different root cause.** Reading which phase timed out tells you where to look.

![Cloudflare 522 phase diagnosis](howto-cloudflare-error-522-phase1-phase2-origin-timeout.svg)

## Phase 1 — TCP SYN handshake (15 seconds)

Cloudflare sent SYN packets to port 80/443 and your origin never replied with SYN+ACK. On a VPS this is almost always a **firewall problem**: UFW, iptables, or Fail2ban silently dropping Cloudflare's edge IP ranges — or a wrong A-record IP in Cloudflare DNS.

Checklist:

- Verify the A/AAAA record in Cloudflare actually points at the origin's public IP.
- From the origin: `ss -tlnp | grep -E ':(80|443)\b'` — is the web server listening on all interfaces (not just 127.0.0.1)?
- Check UFW/iptables rules for drops of Cloudflare's published edge IP ranges (see [Cloudflare's IP list](https://www.cloudflare.com/ips/)).
- Check Fail2ban logs: a busy Cloudflare edge node can trip rate limits and get banned, which reads as an instant Phase 1 522.

## Phase 2 — Origin ACK response (90 seconds)

The TCP connection opened, but the origin never acknowledged the HTTP request. Typical causes:

- **CPU saturation** (100%) — the process accepts the socket but cannot service the request.
- **TCP KeepAlive disabled on the origin** — Cloudflare reuses connection pools between edge and origin; if `keepalive_timeout` is off, connections drop mid-request.
- **Exhausted Nginx/Apache worker connections** — new requests queue until the window lapses.

## The three fixes, in order

1. **Whitelist Cloudflare's IP ranges in UFW and Fail2ban.** All proxied traffic arrives from Cloudflare edge IPs, so rate-limiting tools routinely mistake one busy edge node for a DDoS attack and drop its packets — an instant Phase 1 522. Allow the official IPv4/IPv6 ranges explicitly (e.g., a dedicated UFW rule set or Fail2ban `ignoreip` entries).
2. **Enable TCP KeepAlive in Nginx/Apache.** In `/etc/nginx/nginx.conf`, make sure keepalive is on with a sane timeout so pooled edge→origin connections survive between requests.
3. **Fix SSL/TLS mode mismatches.** With Cloudflare set to *Full* or *Full (Strict)*, the edge connects to your VPS on port 443. If Nginx only listens on port 80 — or the origin certificate has expired — you get Error 521 or 522. Match the SSL mode to what the origin actually serves.

## Distinguishing the cousins

| Code | Meaning | Where it breaks |
|------|---------|-----------------|
| 522 | Connection timed out | Edge → origin TCP/HTTP timeout (Phase 1 or 2) |
| 521 | Web server is down | Origin refused the connection entirely (firewall drop / service down) |
| 502 | Bad Gateway | Your proxy failed *upstream* — different layer than Cloudflare reaching you |

502 and 522 are cousins: one is your proxy failing upstream, the other is Cloudflare failing to reach you. Different failure point, similar symptom.

## References

- [Cloudflare Error 522 (Connection Timed Out): Phase 1 vs Phase 2 Fixes for Your VPS (The Practical Stack, DEV.to)](https://dev.to/thepraticalstack/cloudflare-error-522-connection-timed-out-phase-1-vs-phase-2-fixes-for-your-vps-4lln)
- [Cloudflare IP ranges](https://www.cloudflare.com/ips/)
