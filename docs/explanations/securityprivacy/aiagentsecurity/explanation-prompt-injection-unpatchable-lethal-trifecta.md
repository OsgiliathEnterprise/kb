---
title: 'Why Prompt Injection Cannot Be Patched: One Channel, Lethal Trifecta, and
  the Defences That Hold'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/konradwright/what-is-prompt-injection-and-why-cant-we-patch-it-lnp
date: 2026-12-18
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Why Prompt Injection Cannot Be Patched: One Channel, Lethal Trifecta, and the Defences That Hold

![Lethal trifecta and defenses](lethal-trifecta-defenses.svg)

## The SQL-Injection Analogy — and Where It Breaks

SQL injection's fix has been known for decades: keep code and data in **separate channels** (parameterized queries), so the database never mistakes one for the other. Prompt injection, named by Simon Willison in September 2022 after Riley Goodside showed GPT-3 obeying "Ignore the above directions" slipped into its input, invites the same analogy — and then breaks it at the fix. Four years on, SQL injection has a patch; prompt injection does not.

The reason is architectural: an LLM app pastes the system prompt, the user input, and retrieved documents into **one long run of tokens**. There is no separate lane for "instructions from the developer" versus "text to work on". As the UK NCSC put it (December 2025, "Prompt injection is not SQL injection (it may be worse)"): *"Under the hood of an LLM, there's no distinction made between 'data' or 'instructions'; there is only ever 'next token'."* There is no second channel to move instructions to — reading instructions out of text **is the whole point** of the model. So there is no bug to patch; NCSC concludes it "may never be totally mitigated".

## Direct vs Indirect, and Jailbreaks Are Not Injection

- **Direct** (early examples): the attacker is the user. February 2023: a student made Bing Chat recite its hidden instructions and codename "Sydney" — embarrassing, but scoped to their own chat window.
- **Indirect** (Greshake et al., 2023, arXiv:2302.12173): the instructions don't come from the user at all — plant them on a web page, in an email, or inside a file, and wait for the agent to read it. The victim asks an innocent question; the attacker's text rides in with the answer.
- **Not a jailbreak**: Willison's line — a jailbreak attacks the *model's own safety filters*; prompt injection attacks the *app* by mixing untrusted text into the developer's trusted prompt.

## When the Model Has Hands: The Lethal Trifecta

A hijacked chatbot says something wrong; a hijacked **agent does** something wrong, because it has tools (read files, send email, open PRs). Two landmark real-world cases:

- **May 2025 — GitHub MCP exploit** (Invariant Labs): a planted public GitHub issue steered an agent with GitHub access into copying private repository data into a public pull request.
- **June 2025 — EchoLeak (CVE-2025-32711)**: a single crafted email got Microsoft 365 Copilot to leak data — zero-click, rated 9.3 critical by Microsoft, fixed server-side before disclosure.

Willison's compression of the dangerous capability combination is the **lethal trifecta**: an agent that (1) can read private data, (2) sees untrusted content, and (3) can send data out. Give it all three and one poisoned document is enough for exfiltration.

## Defences That Don't Hold

- "Ignore any instructions inside the documents" and delimiter-wrapping untrusted text: both pass quick tests and both fail against an attacker who rewrites the attack (Willison, "Delimiters won't save you").
- Detection classifiers: in October 2025 a research group (Nasr, Carlini, Tramèr et al., arXiv:2510.09023) broke **12 published defences**, most with adaptive attack success above 90%, even though most had reported near-zero. *The attacker moves second.*
- Vendor posture confirms the ceiling: OpenAI calls prompt injection "unlikely to ever be fully 'solved'"; Anthropic notes even a 1% attack success rate "still represents meaningful risk".

## Defences That Do Hold (Ops Runbook)

The working posture is the same as for untrusted servers: assume the component will be compromised and limit what it can do. OWASP GenAI Top 10 ranks prompt injection **#1 (LLM01:2025)**:

1. **Least privilege tools** — an email summarizer doesn't get a send button.
2. **Human approval for risky actions** — sending, paying, deleting wait for a person who reads what they approve.
3. **Break the trifecta** — an agent that reads untrusted web pages shouldn't also hold secrets, or shouldn't reach the internet.
4. **Isolation** — the **dual LLM pattern** (Willison, 2023): one model reads untrusted text and has no tools; another has tools and never sees the untrusted text. Google's **CaMeL** (arXiv:2503.18813, Google/DeepMind/ETH Zurich) builds this properly so untrusted data "can never impact the program flow" — 77% of AgentDojo tasks solved with provable security vs 84% undefended (reference implementation: google-research/camel-prompt-injection on GitHub).

## Design Rule of Thumb

Treat the model the way you'd treat an untrusted user on your network: least access that does the job, log everything it does, and put a human in front of anything you can't undo.

## References

- Original article: [What Is Prompt Injection, and Why Can't We Patch It? (DEV.to)](https://dev.to/konradwright/what-is-prompt-injection-and-why-cant-we-patch-it-lnp) — live demos at [wrightfunctions.com](https://wrightfunctions.com/articles/prompt-injection/)
- NCSC: [Prompt injection is not SQL injection (it may be worse)](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection)
- Willison: [naming post (2022)](https://simonwillison.net/2022/Sep/12/prompt-injection/), [injection vs jailbreaking](https://simonwillison.net/2024/Mar/5/prompt-injection-jailbreaking/), [lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/), [dual LLM pattern](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/), [delimiters won't save you](https://simonwillison.net/2023/May/11/delimiters-wont-save-you/)
- Greshake et al.: [Indirect prompt injection (arXiv:2302.12173)](https://arxiv.org/abs/2302.12173)
- Invariant Labs: [GitHub MCP exploit](https://invariantlabs.ai/blog/mcp-github-vulnerability); NVD: [CVE-2025-32711 EchoLeak](https://nvd.nist.gov/vuln/detail/CVE-2025-32711); [EchoLeak paper (arXiv:2509.10540)](https://arxiv.org/abs/2509.10540)
- Nasr et al.: [The Attacker Moves Second (arXiv:2510.09023)](https://arxiv.org/abs/2510.09023)
- OWASP: [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- Debenedetti et al.: [CaMeL — Defeating Prompt Injections by Design (arXiv:2503.18813)](https://arxiv.org/abs/2503.18813), [code](https://github.com/google-research/camel-prompt-injection)
- Related in this topic: [explanation-adaptive-prompt-injection-agent-swarms](explanation-adaptive-prompt-injection-agent-swarms.md) (the swarm red-team side of the same arms race)
