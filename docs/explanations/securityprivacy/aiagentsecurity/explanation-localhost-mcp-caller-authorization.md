---
title: Localhost Is Not an Identity for MCP Tools
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/ai-agent-security/localhost-is-not-an-identity-who-is-calling-your-mcp-tools-31oo
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Localhost Is Not an Identity for MCP Tools

Binding an MCP HTTP server to `127.0.0.1` or `::1` restricts direct off-host connections. It does not establish which application made a request. A browser page, extension, another OS user, or unrelated same-user process may still be the caller. Caller authentication and per-tool authorization are separate controls.

![MCP caller boundary controls](explanation-localhost-mcp-caller-authorization.svg)

## What UI-TARS established

The article discusses CVE-2026-81735 in UI-TARS Desktop's shared `mcp-http-server`. The published servers accepted commands without authentication and could default to the IPv6 wildcard `::`, exposing command and filesystem tools to reachable callers. Pluto Security reports exploitation and lists the CVE in its KEV catalog.

Source fix PR #1918 changed the default to `127.0.0.1`, but a bind change did not add caller authentication. The DEV.to article's read-only artifact inspection also found that npm `mcp-http-server` 1.2.4 still contained `::` while the fixed source used `127.0.0.1`; that inspection was not a server execution test. Version numbers alone therefore cannot prove remediation.

Pluto separately describes a loopback/DNS-rebinding issue, identified there as GHSA-h392-jwjc-v348 without a public CVE. Do not conflate that report with proof of exploitation of CVE-2026-81735.

## What each control excludes

| Control | What it can stop | What it does not prove |
| --- | --- | --- |
| Loopback binding | Direct remote-network access | Which local process or browser initiated the request |
| Exact `Host` validation | Rebinding hostnames and unexpected authorities | A native caller can supply an accepted value |
| Exact `Origin` policy | Disallowed browser origins when present | Native callers can choose or omit `Origin`; CORS is not authentication |
| Independent bearer credential | Callers that cannot obtain the secret | Stolen credentials and same-user secret access remain risks |
| Client-launched stdio | Removes the MCP TCP listener | Launcher, executable, descriptors, and wrappers still need control |
| Private Unix socket | Restricts the local endpoint with OS controls | Client compatibility and peer/credential checks remain necessary |

A failed CORS preflight or unreadable response does not prove that no request or side effect occurred. Browser Local Network Access protections also depend on request context and configuration.

## Inventory and choose a boundary

On Linux, inspect listeners with:

```bash
ss -ltnp
```

Look for `127.0.0.1` and `::1` versus `0.0.0.0`, `::`, or other wildcard displays. Map each process to its MCP configuration, launcher, installed package, cache, container, SSH forwarding, network namespace, and host firewall. TCP tools do not inventory stdio launchers or Unix sockets, and command lines or environments may contain secrets.

Choose the caller and lifecycle first:

- Use stdio for one client that launches and supervises a dedicated server.
- Use a restricted Unix-domain socket for several same-host clients when compatible transports exist.
- Use loopback Streamable HTTP only with exact authority/Origin policy, independent credentials, credential lifecycle management, and tool/argument authorization.

Finally, record artifact digests and provenance, inspect effective launch configuration, and test denials. A digest identifies bytes; it does not prove safety.

## References

- [DEV.to analysis and control comparison](https://dev.to/ai-agent-security/localhost-is-not-an-identity-who-is-calling-your-mcp-tools-31oo)
- [Pluto Security UI-TARS disclosure](https://pluto.security/blog/cvss-10-in-bytedance/)
- [UI-TARS source fix PR #1918](https://github.com/bytedance/UI-TARS-desktop/pull/1918)
- [MCP Streamable HTTP specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [Related KB note: Hardening MCP](../../../how-to/securityprivacy/aiagentsecurity/howto-mcp-security-hardening.md)
