---
title: 'X-Forwarded-* vs RFC 7239 Forwarded: Why Spring 7.1 / Boot 4.2 Force You to
  Pick One Dialect'
diataxis: Explanation
domain: backend-engineering
topic: http-frameworks
source: Spring Blog
source_url: https://spring.io/blog/2026-12-17/forwarded-headers-safer-defaults/
date: 2026-12-17
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- explanations
---
# X-Forwarded-* vs RFC 7239 Forwarded: Why Spring 7.1 / Boot 4.2 Force You to Pick One Dialect

Reverse proxies communicate the original request's scheme/host/port/client IP through "forwarded"-type headers. Two dialects coexist:

- **`X-Forwarded-*`** (`X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`, plus the non-standard `X-Forwarded-Prefix`) — the original de facto convention.
- **`Forwarded`** — the standard header defined by **RFC 7239 (2014)** (`Forwarded: for=192.0.2.43;proto=https;host=example.com`).

Spring MVC, WebFlux, and servers like Jetty and Reactor Netty historically supported **both simultaneously**. That lenience turned out to be a footgun.

## The security problem: dual acceptance + untrusted input

Forwarded headers are only meaningful when set by **trusted** proxies. The canonical rule was: *the proxy at the edge of trust must remove **all** forwarded headers arriving from outside*. Two things broke it in practice:

1. **A 2026 investigation by Lauri Koskela** ("Forwarded Without Question") found that despite RFC 7239 being over a decade old, **most reverse proxies, CDNs, and middleware servers ignore `Forwarded` entirely and only manage `X-Forwarded-*`**. So an app configured to trust `Forwarded` may be the only component in the chain that reads it — including whatever a client sends.
2. If the edge cleanup is ever missed (and it only takes one misconfigured hop), a client can inject its own `Forwarded`/`X-Forwarded-*` headers and **manipulate scheme, host, and port** — poisoning redirect URLs, absolute link generation, cookie scoping, and any IP-based allow-listing or rate limiting.

Relying on every admin to write the right proxy rule pushes the burden onto operators. Spring's answer: make the framework accept **exactly one dialect**, chosen explicitly.

## What changed in Spring Framework 7.1

`ForwardedHeaderFilter` (Spring MVC) and `ForwardedHeaderTransformer` (WebFlux) get a new constructor with a boolean that pins the dialect:

```java
ForwardedHeaderFilter filter = new ForwardedHeaderFilter(true); // only RFC-7239 "Forwarded"
ForwardedHeaderFilter filter = new ForwardedHeaderFilter(false); // only X-Forwarded-*
```

- With the new constructor, **only the chosen alternative is ever read** — no silent fallback to the other dialect.
- **`X-Forwarded-Prefix` handling is disabled by default** (it has no RFC equivalent); re-enable with `setUseForwardedPrefix(true)` if you need it.
- The old no-arg constructor (accepts both) is **deprecated for removal in 7.1**.
- Availability: Spring Framework 7.1, **backported to 7.0.9** and enterprise lines **6.2.20 / 6.1.29**.

## What changed in Spring Boot 4.2

Beyond the old choice of *who* processes forwarded headers (server vs framework), there are now three settings, all grouped under the new `server.request.header.forwarded` prefix:

```yaml
server:
  request:
    header:
      forwarded:
        strategy: web-server   # web-server (formerly "native") | framework | none
        naming: X-Forwarded-*  # X-Forwarded-* (default) | rfc-7239
        use-prefix: false      # honor X-Forwarded-Prefix? default false
```

- `strategy` **replaces the deprecated `server.forward-headers-strategy`**.
- `naming` picks the dialect; default remains `X-Forwarded-*` (matching what real proxies actually emit).
- When `strategy=web-server`, Boot configures Jetty and Reactor Netty to use **only** the chosen alternative. Before this change, both servers silently **preferred `Forwarded` over `X-Forwarded-*`** — so a client-supplied `Forwarded` header could outrank the trusted `X-Forwarded-*` set by your proxy. **Tomcat only supports `X-Forwarded-*`** at the server level.
- When `strategy=framework`, Boot creates the `ForwardedHeaderFilter`/`ForwardedHeaderTransformer` pinned to the chosen kind only.

## Decision guide

| Situation | Do |
|---|---|
| Behind a modern proxy you control that can set `Forwarded` | `naming: rfc-7239`, ensure the proxy *strips* any inbound `Forwarded` |
| Behind CDNs/LBs that only understand `X-Forwarded-*` (most of them) | keep default `naming: X-Forwarded-*` — and block/drop `Forwarded` at the edge anyway |
| Need context-path from `X-Forwarded-Prefix` | set `use-prefix: true` deliberately; it is off by default now |
| Cannot upgrade | proxy at the edge of trust must **remove or overwrite both `Forwarded` and all `X-Forwarded-*`** headers coming from clients |

![Forwarded headers trust boundary](forwarded-headers-trust-boundary.svg)

## Underlying principle

Two competing conventions for the same semantic signal is itself a vulnerability class: the component chain *agrees on nothing* unless each layer pins one dialect, and attackers aim their forged header at whichever layer is listening. Prefer one dialect, chosen at each hop, and strip the other at the trust boundary — never rely on "our proxy filters that" as an implicit invariant.

## References

- [The X-Forwarded-* vs Forwarded Header Conundrum — Spring Blog, Rossen Stoyanchev, 2026-12-17](https://spring.io/blog/2026/12/17/forwarded-headers-safer-defaults)
- [Forwarded Without Question — Lauri Koskela's ecosystem-wide investigation of forwarded-header handling](https://www.lkoskela.fi/blog/2026-11-05-forwarded-without-question/)
- [RFC 7239 — Forwarded Headers for HTTP](https://www.rfc-editor.org/rfc/rfc7239)
