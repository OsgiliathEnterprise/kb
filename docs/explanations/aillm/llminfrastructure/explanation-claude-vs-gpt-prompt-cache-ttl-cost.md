---
title: 'Claude 5-Minute vs GPT 30-Minute Prompt Cache TTL: The Cost of Pauses'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: HackerNews
source_url: https://www.requesty.ai/blog/claude-5-minute-prompt-cache
date: 2026-12-02
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# Claude 5-Minute vs GPT 30-Minute Prompt Cache TTL: The Cost of Pauses

Anthropic and OpenAI charge the same per-token cache multipliers on their current models. The difference that changes coding-agent economics is one line missing from every pricing table: the **default cache TTL**. Claude's default prompt cache expires after 5 minutes; GPT's (GPT-5.6 and later) holds for a minimum of 30 minutes. Coding agents pause constantly while humans read diffs or take breaks, so the TTL decides how often the entire conversation prefix must be rewritten at full write price.

## The pricing baseline

| | Claude Opus 5.5 / Sonnet 5.5 | GPT-6.1 Sol |
| --- | --- | --- |
| Cache read | 0.05x input | 0.05x input |
| Cache write (default) | 1.25x input | 1.25x input |
| Default TTL | 5 minutes | 30 minutes (minimum) |
| Longer TTL option | 1 hour at 2.0x write | 12 hours at 2.5x write (Responses API) |
| Read refreshes the timer | Yes | Yes |

Both defaults are confirmed against provider documentation as of 2026-12-03: Anthropic's prompt-caching docs state "By default, the cache has a 5-minute lifetime" (refreshed at no cost on each read, with an optional 1-hour duration at higher write cost), and OpenAI's docs specify that for GPT-5.6 and later "cache writes cost 1.25× the standard … input-token rate for the default 30-minute lifetime," with a 12-hour minimum lifetime at 2.5× in the Responses API.

While an agent loops autonomously (running tests, editing files), requests arrive every few seconds; each cache read resets the TTL on both providers, so the prefix stays warm and reads cost 0.05x. The bill jumps only when the agent stops and waits for a human: after Claude's 5-minute TTL expires, the next turn pays 1.25x across the entire conversation prefix — 25x what a warm read would have cost. One 8-minute break on a 210,000-token Opus session turns a $0.04 cache read into a $1.05 cache write at list price.

## Production measurements (30 days of coding-agent traffic)

Across October 24 – November 22, 2026, on Requesty gateway traffic from Claude Code, OpenCode, Codex, Pi, and Kilo:

- **23.1% of the total Claude bill** went to rebuilding prompt caches that expired while developers were away; on GPT models across the same tools and window the figure was **9.3%**.
- On breaks longer than 30 minutes both families lose roughly the same share (7.8% Claude vs 8.5% GPT), because both caches are gone. The entire gap comes from **5–30 minute breaks: 15.2% of the bill on Claude vs 0.8% on GPT**.
- Counterintuitively, minutes five through ten cost more than overnight breaks: a single 5–10 minute slice eats 8.0% of the whole Claude bill, versus 5.3% for every break over an hour combined.

The gap is not developer behavior: main-agent pauses over 5 minutes happen at identical rates per session length on both model families (e.g., 3.3 pauses/session for 1–4 hour sessions on both). Restricted to a single tool with persistent conversation IDs (OpenCode), pause rebuilds took 30.6% of the Claude bill vs 11.3% on GPT, and the difference came entirely from 5–30 minute pauses (20.2% vs 0.9%).

## The TTL cliffs

Measuring how often a continuing turn reads ≥90% of the prior prompt from cache, plotted against elapsed time since the last request:

- **Anthropic API**: full-hit rate 98.4% between 4:45 and 5:00, then falls to 6.5% at 5:15–5:30. Vertex mirrors it (92.2% → 5.0%).
- **Bedrock** runs the same 5-minute TTL on a slightly friendlier clock: measured start-to-start the hit rate only falls to 54.6% at minute five; measured from end of previous response it drops from 91.3% (4:45–5:00) to 2.5% (5:00–5:15).
- **GPT-6.1 Sol on Azure**: holds 95.8% until 27–29 minutes, hits 52.5% across minutes 29–31, and drops to 1.9% by 31–33 minutes, matching OpenAI's documented 30-minute floor.
- Live verification: after a 12-minute pause, GPT-6.1 Sol read the entire prefix on both OpenAI direct and Azure; every Claude route tested (Anthropic API, Bedrock, Vertex) had evicted the cache and billed a full rewrite after 12–13.5 minutes.

Note: Anthropic and Vertex start the clock when a request *begins*, so slow reasoning turns eat into your 5 minutes (turns running past 5 minutes expire their own cache — 0.19% of input spend in this dataset).

Replaying each family's real sessions under different TTLs (same prompts, gaps, and read multipliers; 1.25x rebuild whenever a gap exceeds the TTL), both families collapse onto the same line: at a 30-minute TTL both lose ~8.7% of the bill. The provider difference is almost entirely the default TTL, not the underlying traffic.

## Mitigations that worked

1. **Keep-alive ping**: while the user is idle, resend the last request with `max_tokens: 0` about every 4.5 minutes. The API reads the cached prefix, returns no output tokens, and restarts the cache timer. In replay this cut the Claude coding bill by ~8–9% net (capped by session depth).
2. **Opt into the 1-hour TTL from the first request** (Claude: writes at 2.0x instead of 1.25x). Two traps:
   - Most tools never do: in the 30-day window OpenCode sent 0% of large Claude writes at 1 hour; Claude Code used it on only 2–10% across most routes.
   - Switching mid-conversation is worse than useless: a turn sent with 1-hour cache markers after a warm 5-minute read *nothing* and rewrote the whole prompt again at the 1-hour price. Set it from the first request, or switch on the first turn after a pause longer than 5 minutes (when the cache is gone anyway).
3. **Size expectations correctly**: with caching, production Claude coding bills ran at ~16.7% of list price (83% saved) — but only if the prefix stays warm. The cache hit rate is the number that decides the bill; the TTL cliff determines how often you lose it.

## Anthropic's official position (December 5, 2026)

When The New Stack put the Requesty numbers to Anthropic, the response was effectively "the 5-minute default is deliberate" — with numbers of its own that sharpen, rather than blunt, the finding:

- **Anthropic's own tests (Claude Opus 5.5 / Sonnet 5.5)**: with requests arriving seconds apart — the agentic-loop pattern — **5-minute caching costs 15–19% less than 1-hour caching** (1.25x writes vs 2.0x writes). Quote: *"The 5-minute cache costs less to write, so it's usually the better value when requests come close together, as they often do when an agent is working."*
- The trap is that human-in-the-loop coding is **not** seconds-apart traffic: **Sonnet 5.5 missed the cache 81.2% of the time after 5–30 minute pauses vs 2.3% for GPT-6.1 Sol** (Requesty, same dataset).
- Sizing: a **20-person team on Opus 5.5 ≈ $1,380/month** in extra cache rebuilds, assuming four 5–30 minute pauses per developer per workday over a 20-day month.
- Pricing anchor both providers matched: Sonnet 5.5 and GPT-6.1 Sol both **$2/M input, $10/M output**; writes 1.25x, reads 0.05x.
- **Claude Code nuance**: inside a subscription's included usage, Claude Code **defaults to the 1-hour cache** for the main conversation. The 5-minute default bites specifically on **API-key auth, cloud routes (Bedrock/Vertex), or paid credits after exceeding subscription allowance** — i.e., precisely the team/API setups Requesty measured.
- For pauses >30 minutes Anthropic concedes the parity numbers: 7.8% (Claude) vs 8.5% (GPT) of spend — the TTL cliff, not the pricing table, is the difference.

Operational reading: Anthropic is not disputing the measurement; it is selling the 5-minute tier for what it is (cheap writes for tight loops). If your workflow has humans reviewing diffs mid-agent, **opt into 1-hour writes from the first request** (or keep-alive ping) — provider defaults optimize for autonomous loops, not oversight gates.

## Key takeaways

- When comparing LLM providers for agentic workloads, default cache TTL matters as much as per-token price: identical multipliers, 34x apart on a coffee break in one measured case.
- Short human pauses (5–30 min) are the dominant cost driver, not overnight gaps.
- A keep-alive ping with `max_tokens: 0` is a cheap, provider-agnostic way to hold a warm cache through idle periods.

## References

- [Claude 5-minute prompt cache vs GPT 30-minute cache: the cost of pauses — Requesty](https://www.requesty.ai/blog/claude-5-minute-prompt-cache)
- [What is prompt caching? How it works on Claude, GPT and Gemini — Requesty](https://www.requesty.ai/blog/what-is-prompt-caching)
- [Prompt caching — Anthropic/Claude platform docs (5-minute default lifetime, 1-hour option)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Prompt caching — OpenAI API docs (30-minute default for GPT-5.6+, 12-hour at 2.5× via Responses API)](https://developers.openai.com/api/docs/guides/prompt-caching)
- [Your coffee breaks could be driving up your Claude API bill — Anthropic explains why — The New Stack (Dec 5, 2026; Anthropic's 15–19% figure, 81.2%/2.3% miss rates, Claude Code 1-hour subscription default)](https://thenewstack.io/claude-prompt-cache-costs/)
- [Optimizing for cost and intelligence — pick the cache duration (Anthropic platform docs)](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)
