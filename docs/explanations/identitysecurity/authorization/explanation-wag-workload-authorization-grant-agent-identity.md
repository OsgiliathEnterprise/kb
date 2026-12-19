---
title: 'Workload Authorization Grant (WAG): Per-Agent Identity Instead of Shared API
  Keys'
diataxis: Explanation
domain: identity-security
topic: authorization
source: TheNewStack
source_url: https://thenewstack.io/anthropic-agent-identity-wag/
date: 2026-12-09
keywords:
- knowledge-base
- authorization
- identity-security
- explanations
---
# Workload Authorization Grant (WAG): Per-Agent Identity Instead of Shared API Keys

On 2026-12-08 Anthropic announced support for the **Workload Authorization Grant (WAG)**, an OAuth-based standard proposal that gives autonomous agents their own verifiable identity — ending the era of fleets of agents sharing one API key. The spec is `draft-carleton-workload-authz-grant` (currently -02, 2026-11-02), co-authored by engineers from **Anthropic, OpenAI, Okta, Defakto Security, and Ping Identity**, and it is in an **IETF adoption call in the WIMSE working group** (opened Nov 30, closes Dec 21, 2026).

## The failure mode of shared keys

When many agents share one credential against the same MCP server:

- **Systems cannot tell which agent is calling** (no per-agent attribution or audit).
- **Agents get more access than they need** (the key's full scope is everyone's scope).
- **Revoking a compromised key takes the whole fleet offline** — you must replace the key for everyone. As The New Stack put it: revoking one compromised API key can disable an entire fleet of AI agents.

Authorization today "often assumes a person is behind every request" — an assumption that breaks when agents act for teams and organizations rather than for a single user whose sign-in they can borrow.

## How WAG works

WAG extends **workload identity federation** (the pattern already used by Kubernetes, CI/CD, and cloud IAM) to agents, on top of OAuth **RFC 7523 JWT authorization grants**:

1. **Once per platform:** an admin registers the platform's **Workload Identity Provider (WIP)** with the resource's authorization server (issuer identifier + how to fetch its keys + policy mapping). No per-agent registration, no client_id, no per-agent secret ever created, stored, or rotated.
2. **Per agent:** the platform creates the agent and assigns an opaque, immutable **Agent Identifier** (carried as the JWT `sub`). It is never reassigned and is scoped to its WIP — the AS records agents by (WIP registration, sub), never by `sub` alone.
3. **Per access:** the WIP signs a short-lived JWT grant (`typ: oauth-wag+jwt`; claims `iss`, `sub`, `aud`, `exp`, `iat`, `jti` required; `scope`, `nickname` optional — `nickname` is display-only, never an input to authorization, and SHOULD be limited to 64 chars). The agent posts it to the token endpoint with `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer` and a `resource` parameter (RFC 8707 — RECOMMENDED; the AS SHOULD restrict the access-token audience to it and MAY reject requests lacking it with `invalid_target`); the AS verifies it **only under keys of the matched WIP registration** (never key material carried in the assertion) and issues an access token under its own policy. The token request may be **unauthenticated** (no client authentication, no per-agent client registration; `client_id` carries no meaning). Where a token-type identifier is needed (e.g. RFC 8693 token exchange), the draft reserves `urn:ietf:params:oauth:token-type:wag`. **No refresh tokens** are issued for this grant; access tokens must not outlive the assertion by much.

```
Admin ──(1) register WIP──▶ Authorization Server
Platform ──(2) create Agent + Agent Identifier──▶ (nothing sent to AS)
Agent ──(3) JWT grant (sub=agent, typ=oauth-wag+jwt)──▶ AS ──access token──▶ Agent ──▶ MCP server
```

The security-critical property: a **previously unseen agent can receive a token** because trust is anchored at the WIP, not per-agent — but revocation is per-agent (the platform simply stops minting grants for that `sub`, and short lifetimes expire issued tokens quickly).

## Where it lands in the ecosystem

![WAG authorization flow](explanation-wag-workload-authorization-grant-agent-identity.svg)


- **Claude Managed Agents / Claude Tag** support WAG in beta (by request): admins add a `wag` credential to a vault, get an issuer URL, register it with the MCP server's AS; Anthropic signs grants per session and exchanges them for access tokens.
- Complements the MCP **Enterprise-Managed Authorization** extension (stable June 2026, manages *employees'* access via IdPs) — WAG covers agents acting **on their own behalf**; user-delegated access still uses vaults/token storage.
- Adoption rationale (Aaron Parecki, Okta): positive feedback at the last IETF meeting; the motivation is "cross-app access for agents" without per-agent admin provisioning.
- On the WIMSE list, the author (Paul Carleton) frames WAG as the far-end adoption path: **WIMSE does the identity/trust-domain work, the RFC 7523 shape is what lets an existing OAuth AS adopt it with only a token-endpoint change**. The Agent Identifier is RECOMMENDED to be a Workload Identifier per `draft-ietf-wimse-identifier`, and WAG is positioned alongside (not competing with) `draft-klrc-aiagent-auth` (AIMS), `draft-reece-wimse-cross-org-delegation`, and `draft-lundholm-kaif`. Early deployment feedback in the adoption call (Jiyun Yao, Anthropic — Slack agent identity): one issuer serves many tenants so the tenant check (draft §6.3) carries the load, and fresh assertion per token request makes single-use `jti` practical.
- The draft is explicitly exploratory (Informational, individual draft, not yet a WG document) — expect changes before RFC.

## Design lessons for agent platforms

1. **Credential = identity**: without per-agent credentials you cannot do least-privilege, attribution, or surgical revocation.
2. **Trust the issuer, not the subject**: per-workload provisioning does not scale; register the *platform* once and let policy consult platform-asserted claims.
3. **Short-lived, refresh-token-free grants** shrink the blast radius that shared long-lived API keys never controlled.
4. Watch the WIMSE adoption call outcome (closes 2026-12-21) and the GitHub tracker `pcarleton/draft-carleton-workload-authz-grant`.

## References

- **The New Stack — Anthropic wants to kill shared API keys, and give AI agents their own identities** (Amanda Caswell, 2026-12-08): [https://thenewstack.io/anthropic-agent-identity-wag/](https://thenewstack.io/anthropic-agent-identity-wag/)
- **Anthropic — Workload Authorization Grant: an open standard for secure agent access**: [https://claude.com/resources/articles/workload-authorization-grant](https://claude.com/resources/articles/workload-authorization-grant)
- **IETF draft-carleton-workload-authz-grant-02** (datatracker): [https://datatracker.ietf.org/doc/draft-carleton-workload-authz-grant/](https://datatracker.ietf.org/doc/draft-carleton-workload-authz-grant/)
- **Claude Managed Agents — Workload authorization grants (operator docs)**: [https://platform.claude.com/docs/en/managed-agents/workload-authorization-grants](https://platform.claude.com/docs/en/managed-agents/workload-authorization-grants)
- **Aaron Parecki — The Workload Authorization Grant: Cross App Access for Agents** (2026-12-08): [https://aaronparecki.com/2026/12/08/12/workload-authorization-grant](https://aaronparecki.com/2026/12/08/12/workload-authorization-grant)
- **WIMSE list — new I-D announcement & adoption call discussion** (Paul Carleton; Jiyun Yao deployment feedback): [https://mailarchive.ietf.org/arch/msg/wimse/4UjEGhAZUt8_JqAse5lxzTQM6zo/](https://mailarchive.ietf.org/arch/msg/wimse/4UjEGhAZUt8_JqAse5lxzTQM6zo/)
- Related in this KB: `../../api-design/request-authentication/explanation-oauth-provider-divergence-1000-apis.md`, `howto-apply-oauth2-authorization-best-practices.md`, `explanation-mcp-step-up-authorization-vs-oauth-incremental.md`
