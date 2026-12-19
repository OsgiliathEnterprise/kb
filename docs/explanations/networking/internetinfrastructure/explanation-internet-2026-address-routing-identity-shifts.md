---
title: 'The Internet in 2026: Address Concentration, RPKI Gains, and Identity Erosion'
diataxis: Explanation
domain: networking
topic: internet-infrastructure
source: HackerNews
source_url: https://ipinfo.io/blog/state-of-the-internet-2026
date: 2026-12-09
keywords:
- knowledge-base
- internet-infrastructure
- networking
- explanations
---
# The Internet in 2026: Address Concentration, RPKI Gains, and Identity Erosion

IPinfo's **State of the Internet 2026** (published 2026-12-08) measures structural changes over Feb–Nov 2026 from its own CDN request data, ping scans, WHOIS feeds from the five RIRs, and routing data. The headline theme: **address blocks are concentrating, routing is getting verifiable, and "who is on the other end" of a connection is becoming harder to trust.**

## The year in seven measured numbers

| Finding | Measurement |
|---|---|
| Cloud IPv4 > US military | Amazon+Microsoft+Google: **305.6M** registered IPv4 vs **299.0M** (US DoD), as of Nov 1; overtook in February after T-Mobile sold Amazon 9.18M addresses |
| RPKI-valid routing | **65.0%** of routed IPv4 on RPKI-valid routes (was 53.1% a year earlier); China **3.7% → 83.0%**; South Korea still &lt;4% among top-10 holders |
| Internet shutdowns | **52 disruptions** measured; Iran's Feb 28–May 26 blackout = **1,940 hours** of full outage, 4× the next longest; power cuts caused 19 of 52 |
| AI agent masquerading | **12.5%** of requests carrying an AI agent's name came from an IP the AI company does not list as its own (56.4M requests sampled, Oct 2026) |
| VPN geo-lies | At **42 of the 50** biggest VPN providers, at least one advertised exit country is not where traffic actually exits |
| Post-quantum SSH | **62%** of SSH servers now support PQ key exchange (44% a year earlier) |
| Satellite as ordinary | Starlink carries **60.1%** of web requests in Niger; top provider by web requests in six countries |

## Why each number matters for engineers

- **Registry records ≠ reality.** 7.0% of IPv4 addresses are *used* in a different country than registered (mostly data-center hubs). GeoIP built on WHOIS alone is systematically wrong; measured location is required. Address concentration into the three hyperscalers also means IP-reputation and blocklists are increasingly deciding access to cloud egress ranges.
- **RPKI is now a defensible default** — two-thirds of routed address space is verifiable, and route-origin validation should no longer be optional in network policy. The laggards are knowable per-country, so peers can be assessed.
- **Agent-aware access control.** One in eight "AI agent" requests is not from that vendor's announced ranges — user-agent-based agent identification is spoofable. This is the measurement-side justification for per-agent cryptographic identity (see the WAG note under identity-security/authorization: verifiable workload identity replaces self-declared agent names).
- **PQ readiness is measurable in the wild.** SSH's jump 44% → 62% in one year is the fastest real-world post-quantum migration signal available; audit tooling should check `kex` algorithms, not vendor claims.
- **Cable faults degrade, they don't disconnect.** Perth–Singapore RTT went 92 → 163 ms while both direct cables were down (Sep–Nov 2026); 4 of Vietnam's 8 international cables failed at once in August. Latency SLOs should model repair-ship timelines, not just failover.
- **New networks boom:** 6,043 new ASNs registered Jan–Nov 2026 (+15% vs all of 2025), mostly via RIPE (+44%) — single-purpose networks (sovereign clouds, stadiums, Timor-Leste's first subsea cable). 162 pre-2010 networks began announcing ~1.2M never-routed addresses.

## Operational takeaways

1. For fraud/security scoring: never trust registered country, advertised VPN country, or agent user-agents — triangulate measured IP data instead.
2. For network policy: require RPKI-valid routes from peers where your region allows it; watch South-Korea-heavy paths if strict validation is enabled.
3. For compliance: PQ-SSH support is now a checkable hardening metric with public baselines.
4. For resilience: single-cable regions need latency (not just availability) alerts — IPinfo ProbeNet-style RTT baselines expose degradation windows.

## References

- **IPinfo — The Internet in 2026 Is Changing Hands, and It's Harder to Tell Who's on the Other End** (João Tomé, 2026-12-08): [https://ipinfo.io/blog/state-of-the-internet-2026](https://ipinfo.io/blog/state-of-the-internet-2026)
- **Full interactive report — State of the Internet 2026**: [https://ipinfo.io/reports/state-of-the-internet-2026](https://ipinfo.io/reports/state-of-the-internet-2026)
- Related in this KB: `explanation-wag-workload-authorization-grant-agent-identity.md` (identity-security/authorization), `explanation-post-quantum-migration-deadlines-december-2026.md` (security-privacy/tls-ssl)
