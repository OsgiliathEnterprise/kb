---
title: 'Running Claude Code Pay-As-You-Go: Three Gateway Setups and What Actually
  Drives the Bill'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/iron_man_bb32fc27aec35771/running-claude-code-pay-as-you-go-three-setups-and-what-each-one-bills-l11
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Running Claude Code Pay-As-You-Go: Three Gateway Setups and What Actually Drives the Bill

## Goal

Use Claude Code on metered (pay-as-you-go) API billing instead of a subscription plan, and understand which configuration choices determine your actual spend.

Claude Code is a terminal agent that talks to whatever sits behind `ANTHROPIC_BASE_URL` using the Anthropic Messages API — so the billing path is swappable without changing your workflow.

## Three Setups

### Option 1: Anthropic's own API key (first-party)

The simplest option when you want Claude models and can pay by card in USD:

1. Buy prepaid credit in the Anthropic Console.
2. Create an API key.
3. Export it for Claude Code; billing is per token, with **prompt cache reads billed at the provider's discounted cached rate** — which matters a lot for an agent that resends the same context on every step.

### Option 2: Self-hosted gateway (LiteLLM and similar)

Run a proxy that speaks the Anthropic Messages API and routes to whichever providers you already pay for. You get full control over routing, budgets, and key management at the cost of operating one more service. LiteLLM publishes a dedicated Claude Code setup page plus cost-cutting guidance (their docs note cache reads bill at roughly 10% of fresh input token price when `cache_control` is set correctly).

```bash
# Point Claude Code at your local proxy
export ANTHROPIC_BASE_URL="http://localhost:4000"
export ANTHROPIC_AUTH_TOKEN="LITELLM_MASTER_KEY"
claude
```

### Option 3: Hosted Anthropic-compatible gateway

A hosted gateway gives you a key and a base URL and handles routing. Use it when you want other model families inside Claude Code, or a payment method the providers don't accept. The configuration shape is identical to Option 2 — only the endpoint changes:

```bash
export ANTHROPIC_BASE_URL="https://your-gateway.example"   # no /v1 — Claude Code appends it
export ANTHROPIC_AUTH_TOKEN="YOUR_KEY"                     # sent as Authorization: Bearer
export ANTHROPIC_MODEL="your-main-model-id"                # any ID your key includes
export ANTHROPIC_DEFAULT_HAIKU_MODEL="cheap-model-id"      # cheap model for background work
claude
```

To make it persistent, put the same values in the `env` block of `~/.claude/settings.json`.

### Verify before a long session

A tiny request catches a wrong URL or key in seconds:

```bash
curl https://your-gateway.example/v1/messages \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"cheap-model-id","max_tokens":16,"messages":[{"role":"user","content":"Reply with K"}]}'
```

## What Actually Drives the Bill

The rate card is not what determines your spend. Four factors matter more:

| Factor | Why it matters | Lever |
| --- | --- | --- |
| **Context size per step** | An agent turn often resends tens of thousands of tokens | Keep sessions focused; start fresh for unrelated work |
| **Cached-input billing** | First-party bills cache reads at a discount (≈10% of input price); gateways differ — some bill all input at the published rate, others discount cache reads | Compare on your real workload, not the rate card |
| **Background model slot** | Claude Code sends lightweight work to the "Haiku" slot | Point `ANTHROPIC_DEFAULT_HAIKU_MODEL` at a cheap model without changing the main model |
| **Tool-use reliability** | Non-Anthropic models differ in how well they follow Claude Code's tool protocol; failures cause retries and wasted tokens | Run a small task before a big refactor when switching models |

Real-world context: teams that added proper prompt caching on top of Claude Code have reported per-developer-day costs dropping from ~$13.20 to ~$7.40 with caching alone — cache-read billing is the dominant lever for long agent sessions.

## Decision Guide

| You want... | Use |
| --- | --- |
| Claude models, USD card, first-party terms | Anthropic API key (Option 1) |
| Full control, already paying several providers | Self-hosted gateway (Option 2) |
| Other model families in Claude Code, one prepaid key | Hosted gateway (Option 3) |

## Notes

- The source article is written by the operator of one hosted gateway (ScaleMax); the technical mechanics above (env vars, cache billing, verification request) are provider-agnostic. Treat any single-vendor recommendation with that in mind.
- Prompt caching discounts only apply when the provider/gateway honors `cache_control` markers — verify on your actual workload before assuming savings.

## References

- [Running Claude Code pay-as-you-go: three setups and what each one bills (DEV.to)](https://dev.to/iron_man_bb32fc27aec35771/running-claude-code-pay-as-you-go-three-setups-and-what-each-one-bills-l11)
- [LiteLLM: 5 ways to cut Claude Code costs](https://docs.litellm.ai/docs/tutorials/claude_code_cut_costs)
- [Anthropic Messages API documentation](https://docs.anthropic.com/en/api/messages)
