---
title: 'Claude Prompt-Cache TTL Economics: The Five-Minute Trap, 1-Hour Writes, and
  Keep-Alive Requests'
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: TheNewStack
source_url: https://thenewstack.io/claude-prompt-cache-costs/
date: 2026-12-06
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# Claude Prompt-Cache TTL Economics: The Five-Minute Trap, 1-Hour Writes, and Keep-Alive Requests

Anthropic's prompt cache has a **five-minute default TTL that includes model generation time** — a design tuned for fast agentic loops that quietly punishes human-paced workflows. Gateway provider **Requesty** analyzed 30 days of production coding-agent traffic (Oct 24 – Nov 22, across Claude Code, OpenCode, Codex, Pi, and Kilo) and found cache rebuilds after 5–30 minute pauses account for **15.2% of observed Claude API spend**, versus **0.8% for GPT models**. This note explains the pricing mechanics behind that gap and the three mitigations Anthropic itself endorses. (Companion: [Prompt Caching for Multi-Turn Coding Agents: The Append-Only Transcript Discipline](../../../how-to/aimachinelearning/resourceoptimization/howto-prompt-caching-append-only-transcript-coding-agents.md) covers keeping the prefix stable; this note covers TTL policy.)

## Why a coffee break costs 26x

The price asymmetry is the whole story (Sonnet 5.5 example, identical to GPT-6.1 Sol base pricing at $2/M input, $10/M output):

| Operation | Cost multiplier vs input rate |
| --- | --- |
| Cache **read** (hit) | **0.05x** |
| Cache **write**, 5-min TTL | **1.25x** |
| Cache **write**, 1-hour TTL | **2x** |

Concrete case from Requesty: a Claude Opus 5.5 session carrying **210,000 tokens of context** — an 8-minute pause turns a **$0.04 cache read into a $1.05 cache write** (~26x). Worse, the TTL clock **starts at request time and includes generation time**: if a reasoning turn takes 4 minutes, you have roughly **1 minute left** to read the output and reply before the cache is gone. Measured miss rates after 5–30 minute pauses: **81.2% (Sonnet 5.5) vs 2.3% (GPT-6.1 Sol)**. For a 20-person team on Opus 5.5 taking four such breaks per day, Requesty estimates **+$1,380/month** in pure rebuild cost.

Anthropic's defense of the default: *"The 5-minute cache costs less to write, so it's usually the better value when requests come close together, as they often do when an agent is working."* Their own benchmarks: with requests arriving seconds apart, 5-minute caching is **15–19% cheaper** than 1-hour caching. For pauses **over 30 minutes** (both providers' caches expired), the rebuild overhead converges: 7.8% of Claude spend vs 8.5% of GPT spend.

## Which TTL to choose: decide at conversation start

Blindly switching everything to 1-hour is wrong: Requesty found it **increases costs for 87–89% of individual sessions** (the 2x write premium on every prefix write). The population is bimodal — **~76% of Claude coding conversations finish within 5 minutes, but sessions lasting over an hour account for ~80% of total spend**. The rules that follow:

- **Agent-style, sub-minute request cadence** → keep the 5-minute cache (cheapest writes).
- **Human-in-the-loop review cadence (5 min – 1 hour between turns)** → choose the **1-hour cache at the start of the conversation**. Critical constraint: *"If pauses between 5 minutes and 1 hour are common, choose the 1-hour cache at the start of the conversation, since switching partway through means rebuilding the cache."* Requesty verified on both Anthropic's API and Google Cloud Vertex AI: flipping the TTL of an active cache rewrites the entire cached prefix.
- **Late discovery** that a session is long-running → don't flip mid-flight; **wait for the cache to expire naturally, then switch to 1 hour**. In Requesty's simulations on conversations that had reached ≥10 turns, this reduced overall Claude spend by **5–7%**.
- **Claude Code defaults**: subscription usage gets a **1-hour cache** for the main conversation; the 5-minute default applies to API-key auth, cloud providers, and paid credits after exceeding the subscription allowance. Since **v2.1.242** you can pin this explicitly: `promptCacheTtl = 1h` for the main conversation while keeping subagents on 5-minute caching via `subagentPromptCacheTtl` (subagents are exactly the fast-cadence workload the 5-minute cache is tuned for).

## Keep-alive pings: clever, conditional, and double-edged

Requesty tested a harness-side keep-alive: after **4.5 minutes of inactivity**, resend the **previous request body** with `max_tokens = 0` and streaming disabled — enough to refresh the TTL, nothing more. Net savings of **8–9%** when keep-alive volume is gated by conversation depth. But:

- Requirements: retain the exact previous request body; same provider, region, and credentials.
- Incompatible with: explicitly enabled thinking, structured outputs, forced tool selection, and Message Batches.
- It **increased** costs for **43–52% of long sessions** in simulation — a ping that arrives after the user already returned, or fires repeatedly into a dead session, is a pure 1.25x write. Gating (depth limits, cancelling on user return) is mandatory, not optional.

## Observability

- **Claude Code v2.1.251+**: `/usage` reports cache hit ratios and miss counts.
- **OpenTelemetry** integration tracks cache read and creation tokens by user and session — the signal you need to detect the 15%-of-bill pathology before it becomes a finance ticket.

## Decision summary

![Five-minute vs one-hour prompt cache TTL timeline](diagram-claude-prompt-cache-ttl.svg)

1. Fast agent loop → 5-min TTL (default, cheapest writes).
2. Human review pauses → 1-hour TTL, **chosen at conversation start**; never flip an active cache — wait for expiry.
3. Harness-controlled sessions → consider gated keep-alive at 4.5 min (`max_tokens=0`, no streaming), and measure, because it back-fires on roughly half of long sessions.
4. Instrument: cache hit ratio per session via `/usage` or OTel; treat "miss rate after pauses" as the FinOps KPI.

## References

- [The New Stack — Your coffee breaks could be driving up your Claude API bill](https://thenewstack.io/claude-prompt-cache-costs/)
- [Requesty — Claude's 5-minute prompt cache analysis](https://www.requesty.ai/blog/claude-5-minute-prompt-cache)
- [Anthropic docs — Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Anthropic docs — Pick the cache duration](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration)
- [Claude Code docs — Prompt caching](https://code.claude.com/docs/en/prompt-caching)
