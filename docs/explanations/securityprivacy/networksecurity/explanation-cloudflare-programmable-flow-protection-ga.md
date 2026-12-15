---
title: Cloudflare Programmable Flow Protection GA — Customer-Written eBPF Packet Filters
  on the Edge
diataxis: Explanation
domain: security-privacy
topic: network-security
source: HackerNews
source_url: https://blog.cloudflare.com/programmable-flow-protection-ga/
date: 2026-12-15
keywords:
- knowledge-base
- network-security
- security-privacy
- explanations
---
# Cloudflare Programmable Flow Protection GA — Customer-Written eBPF Packet Filters on the Edge

Generic DDoS mitigation understands protocols it can parse (HTTP headers, TLS handshakes). For **custom UDP protocols** — game servers, media streams, proprietary tunnels — a UDP flood of random payloads looks almost identical to legitimate traffic, and the only safe fallback (port rate-limiting) punishes real users. **Programmable Flow Protection (PFP)**, now generally available for Magic Transit customers, lets the people who designed the protocol ship a C program that decides, packet by packet, whether ingress UDP traffic to your prefixes passes or drops. It runs compiled to eBPF on Cloudflare's global network, after the existing DDoS mitigations — your application only sees clean traffic.

![PFP packet evaluation pipeline: allowlist, rule expression, blocklist, then the verified program](pfp-packet-evaluation.svg)

## The programming model

A PFP program is a single C function, `cf_ebpf_main`, that receives each ingress UDP packet starting at the IP header and returns `CF_EBPF_PASS` or `CF_EBPF_DROP`. Helper functions give the program:

- **Stateful memory** per source IP or per flow
- **Challenge-response**: drop the first packet from an unknown source, Cloudflare sends a random nonce back; a real client echoes it and is verified for an hour (spoofed sources never receive the nonce, so they never get through)
- **Hashes and keyed hashes**: SHA-256, SHA-512, and (new since beta) BLAKE2b
- **Network Analytics tags** so drops are explainable by reason in the dashboard
- **Parameter maps** (new since beta): per-IP values you update through the API, readable by the program

Execution is **fail-open**: if a program can't run for any reason, the packet passes, so a broken upload never blackholes your traffic. On each server a packet goes through four steps: allowlisted sources pass → if it doesn't match the per-datacenter rule expression it passes → if the program blocklisted the source IP it drops without running → otherwise the program's verdict applies.

## Static verification, not sampling

The critical piece that makes customer code safe on shared edge infrastructure is `pfp-verifier` (Apache 2.0, published on crates.io in the open-source `cloudflare/pfp-tools` repo along with the C headers). It is built on **PREVAIL**, an open-source eBPF verifier based on *abstract interpretation*: instead of running the program on sample packets, it follows every path, tracking what each register could hold (numeric ranges, pointers at known offsets into the packet), and accepts only if it can **prove for every possible input** that:

1. every memory access stays inside memory the program may touch,
2. every loop terminates,
3. every path returns a known verdict.

Omitting a bounds check is caught at upload: parsing header fields without validating the pointer against `headers.data_end` fails with `Upper bound must be at most packet_size`. Runtime isolation is strict on top: user code runs only in **user space** (never the kernel) and may only call approved helpers.

You can run the exact same check locally, since Cloudflare's API uses the same crates.io release with a pinned `clang` and fixed flags:

```bash
git clone https://github.com/cloudflare/pfp-tools.git
cargo install --locked pfp-verifier

clang -O2 -target bpf -mllvm -bpf-stack-size=8192 \
  -Wall -Werror -fno-gnu-inline-asm -Wformat=2 -Wconversion \
  -Wimplicit-fallthrough -Werror=format-security -nostdlibinc \
  -D__x86_64__ -D__LP64__ \
  -I pfp-tools/pfp-headers/include \
  -c quic_initial.c -o quic_initial.o

pfp-verifier quic_initial.o   # prints instruction count (max 10,000)
```

The five example programs in `pfp-tools/examples` verify at 36–165 instructions (`make` builds and checks all of them) — real programs rarely approach the 10,000-instruction cap.

## Testing before deployment

- **PCAP debug endpoint**: upload a capture (up to 5 MB) and get it back with the verdict and tag as a comment on each packet; challenges appear in the capture right after the triggering packet. Compare a legit-traffic capture and an attack capture in Wireshark:

```bash
curl "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/magic/programmable_flow_protection/configs/programs/$PROGRAM_ID/pcap" \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --header "Content-Type: application/vnd.tcpdump.pcap" \
  --data-binary "@capture.pcap" \
  --output annotated.pcapng
```

- **Monitoring mode rules**: deploy the program against live traffic to observe verdicts without dropping anything.
- **Latency budget**: measured across the week before 2026-12-01, 96% of program executions finish under **32 µs** and 99% under **64 µs** — roughly the propagation delay of 6–12 km of optical fiber.

## Protocol patterns that separate floods from clients

Predictable structural invariants are the filter: magic bytes, fixed versions, exact lengths, handshake order.

- **Game servers**: field-by-field header checks (magic, version, message type, declared length) with a distinct tag per drop reason.
- **Shared media ports** (WebRTC carrying STUN/DTLS/TURN/RTP on one UDP port): RFC 9443 first-byte ranges identify the protocol — `b <= 3` STUN, `20–63` DTLS, `64–79` TURN channel data, `128–191` RTP/RTCP v2; everything else isn't media. STUN also carries the fixed magic cookie `0x2112A442` in bytes 4–7.
- **QUIC**: every v1 packet sets the fixed bit `0x40`; RFC 9000 §14.1 requires Initial datagrams to be padded to ≥1,200 bytes, so drop smaller ones at the edge. Compute payload length from bytes *actually received*, never the attacker-controlled UDP length field (the example compiles to 67 instructions).
- **WireGuard**: type byte + three zero bytes, and fixed sizes per message type — 148 (handshake initiation), 92 (response), 64 (cookie reply), transport data ≥32 bytes in steps of 16.

## Why it matters

PFP is the first DDoS service that runs *customer-written* code on the provider's network for their own protocols. The generalizable pattern: **abstract-interpretation verification + userspace isolation + fail-open semantics** is what makes tenant-authored packet logic viable on shared infrastructure — the same recipe (verifier gate → sandboxed runtime → safe default) applies to any edge programmability platform.

## References

- Original announcement: [Programmable Flow Protection is now generally available — Cloudflare Blog](https://blog.cloudflare.com/programmable-flow-protection-ga/)
- Product docs: [Cloudflare DDoS Protection — Programmable Flow Protection](https://developers.cloudflare.com/ddos-protection/advanced-ddos-systems/programmable-flow-protection/)
- Tools & headers: [cloudflare/pfp-tools on GitHub](https://github.com/cloudflare/pfp-tools), [pfp-verifier on crates.io](https://crates.io/crates/pfp-verifier)
- Verifier foundation: [PREVAIL (elazarg/prevail-rust)](https://github.com/elazarg/prevail-rust)
- Related: [[explanation-cloudflare-security-audit-skill-multi-phase-agent-audits]], [[explanation-tor-0-4-9-17-relay-ddos-defense]]
