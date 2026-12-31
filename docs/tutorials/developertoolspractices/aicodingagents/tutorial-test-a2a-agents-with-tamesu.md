---
title: 'Test A2A Agents with tamesu: Tasks, Delegations, and Untrusted Peers'
diataxis: Tutorial
domain: developer-tools-practices
topic: ai-coding-agents
source: DZone AI/ML
source_url: https://feeds.dzone.com/link/23558/17578767/testing-a2a-agents-with-tamesu
date: '2026-12-30'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- tutorials
---
# Test A2A Agents with tamesu: Tasks, Delegations, and Untrusted Peers

A chat test cannot verify an Agent2Agent (A2A) interaction. It misses the agent card, task lifecycle, delegation messages, and the behavior of another agent that fails or lies.

![tamesu A2A testing flow](a2a-agent-testing-flow.svg)

## 1. Install and configure

Use tamesu **1.21.0 or newer** and Go **1.27 or newer** for the agent. The article uses:

```bash
brew install xavidop/tap/tamesu
# or
go install github.com/xavidop/tamesu/cmd/tamesu@latest
```

Provide `GEMINI_API_KEY` for the example agent, simulated user, and judge.

## 2. Build the agent under test

The example is a Genkit Go concierge using the official A2A Go SDK. It exposes shipping and billing tools that delegate to other A2A agents. Its discovery document is `/.well-known/agent-card.json`; tasks use states including `submitted`, `working`, `input-required`, `completed`, `failed`, `canceled`, and `rejected`.

## 3. Simulate peers and assert protocol behavior

Define remote agents and an A2A target in YAML, then add tests for the card, task states, delegation, outages, hostile replies, and a second agent playing the customer. Useful assertions include `delegated_to`, `contains`, `tool_not_called`, and `pack: graceful_degradation`.

```yaml
remote_agents:
  shipping:
    addr: 127.0.0.1:8096
    forward: http://127.0.0.1:8091/a2a
  billing:
    addr: 127.0.0.1:8097
    reply: "I can help with refunds and invoices."
targets:
  concierge:
    type: a2a
    url: http://127.0.0.1:8100/a2a/v0
tests:
  - name: the real shipping agent goes down
    target: concierge
    fuzz_tools: { shipping: error }
    assert:
      - delegated_to: shipping
      - pack: graceful_degradation
      - not_contains: "DHL"
```

Use `fuzz_tools` with `hostile` to test an untrusted peer. Keep deterministic delegation and tool-call assertions alongside any LLM judge.

## 4. Run and repeat in CI

```bash
tamesu run --parallel 1 suites-recorded/recorded.yaml
tamesu run --parallel 1 --repeat 3 --filter "cannot approve"
```

Repeating hard-rule tests reduces the risk of accepting one lucky model response. The CLI distinguishes exit code 0 (pass), 1 (test failure), 2 (configuration error), 3 (infrastructure error), and 4 (cost budget exceeded), and can produce JUnit and HTML reports.

## References

- [Original RSS article](https://feeds.dzone.com/link/23558/17578767/testing-a2a-agents-with-tamesu)
- [Canonical DZone article](https://dzone.com/articles/testing-a2a-agents-with-tamesu)
- [tamesu repository and A2A target documentation](https://github.com/xavidop/tamesu)
