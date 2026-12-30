---
title: 'Iron Curtain: From Plain-English Constitutions to Deterministic Agent Enforcement'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: HackerNews
source_url: https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
## Architecture

The GitHub interview with Niels Provos describes Iron Curtain as a research system for running untrusted AI agents. The official repository confirms the central enforcement idea: a plain-English constitution is compiled by an LLM pipeline into a deterministic policy, with generated tests used to validate the rules.

The security boundary is important. The runtime policy engine does not ask an LLM to decide whether a tool call is safe on every invocation. It applies deterministic rules to MCP tool calls and returns `allow`, `deny`, or `escalate`.

![Iron Curtain constitution-to-policy pipeline](ironcurtain-policy-pipeline.svg)

## Execution modes and network controls

The repository documents two modes:

- **Builtin Agent Code Mode:** V8 isolates run structured MCP requests.
- **Docker Agent Mode:** the agent runs in a container without direct public-network access. A host-side TLS-intercepting proxy enforces host allowlists and rewrites fake keys to real keys at the boundary.

The default policy allows read-only tools, while mutating actions require escalation. These details come from the official README; Iron Curtain was not installed or exercised in this run, and its prototype interfaces may change.

The documented installation requires Node.js 24 or 26 (Node.js 25 is unsupported):

```bash
npm install -g @provos/ironcurtain
ironcurtain setup
```

## Honeypot context

The interview also describes decoy websites containing prompt-injection traps to observe agent behavior. This should remain an authorized, isolated research technique. A honeypot can provide evidence about a specific agent run, but observed behavior alone does not prove a general compromise or a safe production configuration.

Related existing notes cover a different verified-policy design in [Tether](explanation-tether-verified-policy-engine.md) and an LLM honeypot network in [Vectoral](explanation-vectoral-llm-honeypot-network.md).

## References

- [Niels Provos on bcrypt, honeypots, AI agents, and imagining how things go wrong — original RSS/GitHub Blog URL](https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/)
- [Canonical GitHub Blog page: Iron Curtain, constitution compilation, and honeypots](https://github.blog/ai-and-ml/ai-and-ml-research/niels-provos-on-iron-curtain-security-constitution-compilation-and-honeypots/)
- [Iron Curtain repository and README](https://github.com/provos/ironcurtain)
