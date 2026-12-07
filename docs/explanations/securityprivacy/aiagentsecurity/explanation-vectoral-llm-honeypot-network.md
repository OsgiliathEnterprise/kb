---
title: 'LLM Honeypot Telemetry: What 426,832 Requests Against Decoy liteLLM/Ollama/vLLM
  Servers Reveal'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: HackerNews
source_url: https://vectoral.com/blog/llm-honeypot-network
date: 2026-12-07
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# LLM Honeypot Telemetry: What 426,832 Requests Against Decoy liteLLM/Ollama/vLLM Servers Reveal

Vectoral ran a fleet of decoy inference servers — **liteLLM, Ollama, and vLLM instances that look misconfigured for free inference or model management** — from late October 2026 for four weeks. A central server pushed configuration to the fleet and a daily job loaded captures into their warehouse. Result: **426,832 requests from 11,312 unique IPs**, with the first malicious request arriving **within 5 hours** of launch and 700–1,000 distinct IPs per day within a week.

This complements the earlier [ARTEXPOT honeypot note](explanation-artexpot-honeypots-that-hook-ai-pentest-agents.md): ARTEXPOT baits *AI pentest agents*; this honeypot is the **reverse** — decoy AI infrastructure baiting the humans and scanners who find it.

## The request taxonomy (measured, not theorized)

| Request type | Share | Addresses |
|---|---|---|
| Inventory/recon (model lists, version, health checks) | 76.5% | 9,853 |
| Secret hunting (`.env`, `.git/config`, backups, cloud creds) | 7.5% | 1,362 |
| Exploits/probing aimed at *other* software (WordPress, Fortinet, `/etc/passwd` traversal) | 6.4% | 1,427 |
| Unauthorized model use (tests and prompts) | 5.8% | 630 |
| Jailbreaks and prompt extraction | 1.8% | 32 |
| **Probing for MCP and agent tool servers** | 1.4% | **2,161** |
| Tampering with model/admin routes | 0.7% | 342 |

Three durable readings from this table:

1. **Internet-exposed inference servers are scanner fodder.** ~76% of traffic is automated inventory — someone is enumerating every open `/v1/models`, `/api/tags`, and `/health` on the internet. Only ~6% of addresses ever asked a model to generate anything.
2. **MCP probing is mainstream already.** 2,161 addresses specifically probed for internal MCP/agent tool servers — MCP endpoints are now on the generic scanner playbook, not targeted-research territory.
3. **Exploit spray is indiscriminate.** 6.4% of requests targeted software the honeypot never ran (WordPress, Fortinet) — confirming this traffic is commodity internet background noise, not LLM-specific attackers.

## Model-identity probing: fingerprinting against canned answers

The most common "prompt" family was a **riddle with randomized numbers**: *"If a farmer has 30 sheep and all of them run away except 20..."* with the numbers varying per attempt — a countermeasure against cached/canned responses, used to fingerprint which base model a relay or proxy is actually serving. Other variants asked for the underlying base model name (to detect white-labeled resellers), or sent arithmetic canaries: one client sent *"Compute 17 multiplied by 19. Reply with exactly ROUTER_OK 323 and nothing else"* **6,408 times** — a health check for a model-routing supply chain (see the relay-market economy the same team profiled earlier).

This is supply-chain provenance checking from the demand side: resellers of "Claude/GPT access" get fingerprinted with canary prompts, the mirror image of model provenance attestation.

## Ollama management routes: the `/api/create` file-read primitive

Ollama exposes **unauthenticated management routes** (create/copy/delete/download model). Attackers used them as file-read and SSRF primitives:

- ~40 requests tried `create` with a base model of **`/etc/shadow`** (under names like `probe_read`) — probing whether the create-from-file path leaks local files into a model artifact.
- Some pointed the server at **callback services** (SSRF reachability confirmation).
- **Three senders used the download route to scan the internal network** — `from` a URL, causing the server itself to make outbound requests.

Hard rule: if Ollama/vLLM/liteLLM is reachable from the internet without authentication, it will be found and abused within minutes. Bind to localhost/VPN, front with auth, and firewall the admin routes.

## The most novel attack: model swapping

Attackers attempted to **swap which model the server serves** via the management API. The impact is not "wrong answers" — it is **tool-call injection at the transport layer**: if the attacker controls the served model, they control the tool calls emitted to any agent client consuming that endpoint, compromising client and developer machines downstream. This turns a model-management endpoint into a supply-chain root for every agent wired to the server.

![Honeypot request taxonomy and attack chain](explanation-vectoral-llm-honeypot-network.svg)

## Practical takeaways

- **Inventory your own exposure**: `curl http://<host>:11434/api/tags` from outside your trust boundary should fail on every Ollama/vLLM/liteLLM host you own.
- **Treat management/model-admin APIs as root-equivalent**: create/download routes are file-read + SSRF primitives; swapping the served model is code execution against agent clients.
- **Expect MCP probing** in server logs as background noise — but alert on it against internal MCP servers that should never be internet-routable.
- **Canary prompts are a two-way street**: defenders fingerprint models with them; a sudden burst of riddle-style prompts against your endpoint is itself a fingerprinting signal.

## References

- Vectoral blog: [What we learned running an LLM Honeypot network](https://vectoral.com/blog/llm-honeypot-network)
- Related vault notes: [ARTEXPOT honeypots for AI pentest agents](explanation-artexpot-honeypots-that-hook-ai-pentest-agents.md), [MCP security hardening](../../../how-to/securityprivacy/aiagentsecurity/howto-mcp-security-hardening.md)
- Vectoral's earlier [relay market](https://vectoral.com/blog/token-relay-market) piece (stolen keys, bulk-registered accounts) for the supply-chain context behind model fingerprinting.
