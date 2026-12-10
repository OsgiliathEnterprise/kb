---
title: 'Docker MCP Gateway: What 10 Advisories in 11 Months Reveal About Enforcement
  That Cannot Prove Itself'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/correctover/tian-xiu-6-ge-cve-bu-suan-wan-docker-mcp-gateway-shi-ge-yue-shi-tiao-gong-gao-de-fu-pan-125
date: 2026-12-10
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Docker MCP Gateway: What 10 Advisories in 11 Months Reveal About Enforcement That Cannot Prove Itself

![Root-cause classes across the ten advisories](explanation-docker-mcp-gateway-advisory-patterns.svg)

## The record (from the repo's own advisory feed, Dec 2025 – Oct 2026)

| Disclosed | Advisory | CVE | Severity | Issue |
| --- | --- | --- | --- | --- |
| 2025-12-03 | GHSA-46gc-mwh4-cc5r | CVE-2025-64443 | high | DNS rebinding while running MCP Gateway |
| 2026-06-16 | GHSA-r2xf-7jw5-pjg6 | CVE-2026-55887 | high | parameter injection via OCI image label YAML |
| 2026-07-09 | GHSA-625j-rw87-4ghr | CVE-2026-76093 | low | SSRF via attacker-controlled remote server URL |
| 2026-07-09 | GHSA-6pq5-p7fc-7xhq | CVE-2026-76095 | medium | arbitrary host file read via `file://` server references |
| 2026-07-09 | GHSA-m5m2-mrxf-7j7q | CVE-2026-76097 | medium | tool-name shadowing when aggregating servers |
| 2026-07-09 | GHSA-mqq5-qh4g-2g8g | CVE-2026-76099 | critical | unvalidated config-driven bind mount → host RCE |
| 2026-07-09 | GHSA-6m8f-w97w-99h7 | CVE-2026-76094 | high | image signature verification disabled by default |
| 2026-07-09 | GHSA-g879-4j4f-6vj7 | CVE-2026-76092 | critical | proxied tools reachable unauthenticated in container mode |
| 2026-10-08 | GHSA-jfp6-4vv7-6m6c | — | medium | malformed downstream resource URI crashes the gateway |
| 2026-10-13 | GHSA-qg99-jrvf-j9fh | — | medium | case-variant tool names bypass reserved-name collision check |

Two structural facts stand out:

1. **The July batch was not one broken version.** All six were fixed in 0.43.1, but
   their affected ranges started at six different versions (signature check from
   0.4.1, bind mount from 0.9.3, SSRF from 0.13.0, shadowing/unauth from 0.25.0,
   `file://` from 0.35.0) — six independent design assumptions surfacing on one day.
2. **Fixes did not converge.** GHSA-qg99 (Oct 2026, fixed in 0.44.1) affects
   `>= 0.43.1` (vulnerable range v0.43.1–v0.43.3; CWE-178, CVSS 6.3) — *the very
   version that fixed the July batch*. The collision check added in July was real;
   it compared reserved/registered names case-sensitively while the allowlist
   matched case-insensitively, so a case variant of a built-in tool such as
   `mcp-exec` slipped past the guard. Upgrading moved operators from a known-bad
   state to an unknown one, and no changelog reveals that. Deployments with
   tool-name prefixing enabled are not affected (a documented workaround).

## Root causes: six advisories, one pattern

- **Validation at the parse boundary, not at the sink.** `clientpool.go` accepted a
  remote server URL without checking whether it resolves to internal addresses;
  `ResolveFile` in `workingset.go` accepted `file://` references without constraining
  the resolved path; tool aggregation accepted tool names without per-server scoping.
  Three inputs, three sinks, one missing discipline: *validate values against runtime
  constraints where they are consumed, not where they are parsed*.
- **Config trusted because it came from a config file.** Bind-mount paths accepted
  without checking for sensitive host directories — yet a bind mount is a
  root-equivalent primitive. Signature-verification code existed but defaulted off,
  which is equivalent to absent. In the MCP ecosystem config is assembled from
  catalogs, registries, shared profiles and third-party server definitions:
  **a trusted file origin is not a trusted value origin**.
- **A control that was never installed.** In container mode the bearer-token auth
  middleware was never wired onto `/sse` and `/mcp` — on a gateway whose entire
  purpose is authenticating and authorizing tool calls. Not a subtle logic bug: a
  designed, documented control absent from one deployment path, detected by nobody.

The same class appeared at AWS two weeks later: GHSA-29w2-fq35-v728 (CVE-2026-16584,
AWS API MCP Server) — startup initialization failure caused policy checks to be
**silently skipped for the whole process lifetime**. No error, no log, health checks
pass. Different bug, same category: *the enforcement layer has no way to prove it is
enforcing*.

## The operational lesson: "we fixed it" is not a verifiable claim

Ops due diligence after the July batch (read advisory → check version → upgrade to
0.43.1 → close ticket) is correct but insufficient, because GHSA-qg99 covers
`>= 0.43.1`. Version numbers, config switches ("signature verification: enabled")
and log volume are all **claims about intent**; none is evidence of runtime behavior.
A gateway can report verification enabled and still pull an unsigned image through a
path that skips it; it can install auth middleware and still expose an endpoint from
another router; it can log every tool call and still allow a policy-violating one —
logging is not enforcement.

The article proposes checking **behavior, not versions**: machine-checkable runtime
conformance assertions (input-validation at sinks, execution-time policy for
permission-boundary operations, per-request auth asserted at boot and continuously,
missing control = hard fail). Public conformance vectors exist at
`DSHCorrectover/ccs-conformance-vectors` (a personal submission, not a standard —
treat accordingly), with the value lying in the principle: *a runtime that fails the
checks can be shown to fail by a third party without reading its source*.

## Checklist for anyone running an MCP gateway

- Inventory advisories by *affected range*, not by fix date — later CVEs can cover the fixed version.
- Test behavior directly: probe `/sse`/`/mcp` unauthenticated; attempt a `file://` server reference; attempt DNS-rebinding names; register case-variant tool names.
- Treat registry/catalog-supplied config as attacker-influenced input; require signature verification *on*, and prove an unsigned pull fails.
- Prefer gateways that fail hard when an enforcement control is absent over ones that serve traffic silently unchecked.

## References

- DEV.to post: [Six CVEs in One Day Was Not the End (Docker MCP Gateway retrospective)](https://dev.to/correctover/tian-xiu-6-ge-cve-bu-suan-wan-docker-mcp-gateway-shi-ge-yue-shi-tiao-gong-gao-de-fu-pan-125)
- Docker MCP Gateway advisories: [github.com/docker/mcp-gateway/security/advisories](https://github.com/docker/mcp-gateway/security/advisories)
- AWS API MCP Server advisory: [GHSA-29w2-fq35-v728](https://github.com/awslabs/mcp/security/advisories/GHSA-29w2-fq35-v728) / [CVE-2026-16584](https://nvd.nist.gov/vuln/detail/CVE-2026-16584)
- Conformance vectors: [DSHCorrectover/ccs-conformance-vectors](https://github.com/DSHCorrectover/ccs-conformance-vectors)
- Related: [[howto-mcp-security-hardening]], [[explanation-signed-requirement-manifests-agent-handoffs]]
