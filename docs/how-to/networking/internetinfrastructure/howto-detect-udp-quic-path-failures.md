---
title: Detect Silent UDP/QUIC and Path MTU Failures
diataxis: How-to Guide
domain: networking
topic: internet-infrastructure
source: DEV.to Tech News
source_url: https://dev.to/brigadirfound/ping-says-alive-users-say-dead-catching-silent-udpquic-drops-and-mtu-blackholes-in-one-2fj2
date: '2026-12-29'
keywords:
- knowledge-base
- internet-infrastructure
- networking
- how-to
---
# Detect Silent UDP/QUIC and Path MTU Failures

ICMP and TCP can succeed while UDP or HTTP/3 fails because a middlebox, stateful firewall, or ISP drops only one protocol. A green `ping` therefore does not prove that a QUIC path is healthy.

The `net-path-probe` tool checks DNS TTL, ICMP, TCP/TLS, QUIC/UDP, and optionally path MTU. Its QUIC probe sends a 1200-byte Initial-shaped datagram with a reserved grease version (`0x1a2a3a4a`) to elicit Version Negotiation. RFC 9000 section 5.2.2 says a server SHOULD respond, but permits limiting responses; section 6.3 also allows reserved-version packets to be ignored. The implementation does not include a Packet Number, so this is a diagnostic probe, not a complete Initial conformance test.

## Run the probe

```bash
git clone https://github.com/brigadirfound/net-path-probe.git
cd net-path-probe

python3 -m net_path_probe cloudflare.com
python3 -m net_path_probe cloudflare.com google.com 1.1.1.1 --port 443
python3 -m net_path_probe cloudflare.com --json
```

Bind to a specific local interface and discover the path MTU with:

```bash
python3 -m net_path_probe edge.example.com --port 443 \
  --bind 192.168.1.50 --mtu
```

The tool requires Python 3.10+ and uses only the standard library. Its JSON output is suitable for scripts, cron, and alerting.

## Interpret the verdicts

- `HEALTHY_ALL`: DNS, ICMP, TCP/TLS, and QUIC/UDP all responded.
- `UDP_PATH_FILTERED`: ICMP/TCP worked but QUIC/UDP received no replies.
- `ICMP_BLOCKED_SERVICE_UP`: ICMP was filtered while other services worked.
- `TCP_TLS_DEGRADED`: TCP connected but the TLS handshake failed.
- `CERT_EXPIRING_SOON`: the certificate expires within 14 days.
- `UNREACHABLE`: all probed layers failed.

## Limits

A silent random UDP payload is not proof of filtering because the remote server may simply ignore it. A Version Negotiation response is stronger evidence than silence, but silence can still mean filtering, endpoint policy, or a non-compliant/ignoring endpoint. Path MTU discovery searches DF payload sizes and does not replace an end-to-end application test. Validate the tool against your own QUIC endpoint before using its verdict for incident response.

## References

- [DEV.to article and probe commands](https://dev.to/brigadirfound/ping-says-alive-users-say-dead-catching-silent-udpquic-drops-and-mtu-blackholes-in-one-2fj2)
- [`net-path-probe` repository](https://github.com/brigadirfound/net-path-probe)
- [RFC 9000: QUIC](https://www.rfc-editor.org/rfc/rfc9000)
