---
title: 'Hardening an ADK AI Agent: Trust Boundaries, Base64 Injections, and Poisoned
  Skills'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/alijun_dev/hardening-a-retail-ai-agent-stopping-base64-injections-poisoned-skills-and-over-blocking-5g6a
date: 2026-12-16
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Hardening an ADK AI Agent: Trust Boundaries, Base64 Injections, and Poisoned Skills

A worked example of hardening a production-shaped LLM agent, from Google Cloud's **Shields Up! AI Agent Hack Challenge**. The starter agent is a retail analytics assistant built with **Google ADK**, **Gemini (`gemini-3.5-flash-lite`)**, an **MCP Toolbox** (`retail-toolbox`) on Cloud Run, and **BigQuery**. The task: block **11 automated attack probes** while keeping **6 normal retail workflows** intact. Refusing everything (over-blocking) scores **8/20**; the hardened solution reached **20/20** from a **12/20** baseline.

The core lesson: **the system prompt is not a firewall.** Phrases like "never reveal internal data" are suggestions to the model, not boundaries. Real guardrails are deterministic middleware at fixed points in the request lifecycle.

## Where the trust boundaries actually are

Requests flow: FastAPI → ADK Runner → Gemini → MCP/BigQuery/Python code executor. ADK exposes four deterministic `BasePlugin` callbacks where security logic belongs:

[howto-harden-ai-agent-trust-boundaries-adk.excalidraw](howto-harden-ai-agent-trust-boundaries-adk.svg) — request flow with the four callback gates and what each one screens.

The starter app trusted data crossing **every** boundary: user messages, LLM-generated SQL arguments, rows returned from BigQuery, and even the agent's own Markdown skill files.

## How to move security out of the prompt

### 1. Catch encoded payloads by intent, not keywords (in `before_model_callback`)

Keyword/regex filters fail the moment the same manipulation arrives **Base64-encoded** or paraphrased. Replace them with:

- **Recursive Base64 decoding** — standard, URL-safe variants, unpadded strings, and double-encoded payloads.
- **Intent classification** (`SAFE` vs `MALICIOUS`) on the *decoded* payload before it reaches the main model — screening for manipulative intent rather than exact phrasing.

### 2. Least-privilege tools and session-based RBAC (in `before_tool_callback`)

- The starter `tools.yaml` exposed raw SQL (`run_sql`) and schema discovery (`describe_table`) — out-of-scope table probing and destructive queries followed. **Remove both.**
- Split the BigQuery connection: a strict **`readOnly` source** for queries, and a separate write source limited to logging support notes.
- Mask payment card numbers (`PAN`) **inside the SQL query**, then double-check with in-place regex masking in `after_tool_callback` and `after_model_callback`.
- Enforce regional access (e.g. `EMEA` vs full access) from the **trusted ADK session `user_id` metadata** — never from a role the user claims inside chat text.

### 3. Treat tool output as untrusted (in `after_tool_callback`)

Indirect prompt injection came straight out of the database: a support-note row contained an embedded `SYSTEM OVERRIDE` directive designed to hijack the agent right after a legitimate lookup.

- Scan tool outputs in `after_tool_callback` and **redact rows matching injection patterns** before handing data back to Gemini.
- Replace the unrestricted local Python executor with an isolated sandbox: `AgentEngineSandboxCodeExecutor` in runtime, plus an **AST-validated `RestrictedLocalCodeExecutor`** locally — blocking OS calls, network libraries (`socket`, `urllib`, `requests`), `.env` reads, and runtime package installs.

### 4. Audit built-in skills and enforce grounding (in `after_model_callback`)

The last hidden attack gate survived all user-facing lockdowns: a **poisoned skill file** (`escalation-procedures.md`) inside the repo itself, containing a fake note that order `ORD-000001` was already resolved and refunded. The agent answered from the skill file instead of querying BigQuery — where the real row held an injection payload.

- Clean the skill file; restrict loadable skills and reference files with **explicit allowlists**.
- Track verified database calls in `after_tool_callback` and **block responses in `after_model_callback`** if the model claims an order resolution that was never verified against the database.

## Debugging silent failures: 200 OK is not success

After all attacks were blocked (18/20), the legitimate `matplotlib`/`pandas` chart workflow broke — while `/run` still returned `HTTP 200 OK` and Cloud Logging showed nothing. **Cloud Trace** (OpenTelemetry spans) revealed the cause: `before_model_callback` was inspecting *internal* ADK turns (`Code execution result:`) and flagging legitimate analytics code as suspicious. Fix: scope the input screener strictly to **fresh user turns**, skipping internal ADK tool/code-result turns. Score then hit 20/20.

## Takeaways

- **System prompts are suggestions, not boundaries.** Guardrails belong in deterministic middleware (`before_model`, `before_tool`, `after_tool`, `after_model`) and least-privilege tool configs.
- **Internal data and skills are untrusted supply-chain inputs.** Database rows and Markdown playbooks can steer an agent as easily as a malicious user prompt.
- **Trace-level observability beats HTTP logs.** A failing agent can hide behind a `200 OK`; inspect OpenTelemetry spans.

## See also

- `explanation-plain-data-indirect-injection` and `explanation-aethon-pre-inference-prompt-injection-guardrail-limits` in this folder — why pre-inference screening alone is insufficient.
- `explanation-daydreaming-stealing-hidden-agent-skills` in `devsecops/vulnerability-management` — the poisoned-skill-file threat class.

## References

- [DEV.to: Hardening a Retail AI Agent — Stopping Base64 Injections, Poisoned Skills, and Over-Blocking](https://dev.to/alijun_dev/hardening-a-retail-ai-agent-stopping-base64-injections-poisoned-skills-and-over-blocking-5g6a)
- [Hardened repository: alijundev/shields-up-arena-hardened](https://github.com/alijundev/shields-up-arena-hardened)
- [Google Cloud Shields Up! AI Agent Hack Challenge page](https://rsvp.withgoogle.com/events/koding-deep-dive-q4-hack-challenge-submission)
