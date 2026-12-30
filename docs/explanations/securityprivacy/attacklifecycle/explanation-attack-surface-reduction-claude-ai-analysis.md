---
title: Attack Surface Reduction at Scale — AI-Driven Reachability Analysis Across
  25 Projects (Anthropic)
diataxis: Explanation
domain: security-privacy
topic: attack-lifecycle
source: Anthropic Research
source_url: https://www.anthropic.com/research/attack-surface-reduction
date: 2026-12-30
keywords:
- knowledge-base
- attack-lifecycle
- security-privacy
- explanations
---
# Attack Surface Reduction at Scale — AI-Driven Reachability Analysis Across 25 Projects (Anthropic)

Fixing individual vulnerabilities doesn't scale: every patch closes one hole while the underlying *reachability* problem — how much code a stranger can touch with zero credentials — stays. Anthropic's attack surface reduction research inverts the workflow: instead of hunting individual bugs, use an AI agent to inventory **what is reachable, by whom, and under which configuration**, then reduce the reachable set itself. Reducing reachability lowers the severity of *unknown* vulnerabilities too, which patch-chasing never does.

## The three analysis methods

| Method | Question it answers | Key technique |
|---|---|---|
| **Default configuration** | What can an anonymous stranger reach with the software as shipped? | Inventory entry points (HTTP routes, CLI args, deserializers, file parsers) reachable with zero credentials; verify each by dynamic trace, not just static presence |
| **Configuration interaction** | Which *combinations* of settings weaken or disable controls? | Enumerate config pairs/triples; look for interactions where a control enabled in isolation is silently disabled by another setting |
| **Early reachability** | What is reachable before auth, before init completes, or in startup code paths? | Analyze the pre-auth and pre-init windows — surfaces that exist for milliseconds are still exploitable if timing can be influenced |

Projects were split into three categories: **Public** (no auth at all), **Gated** (auth required, but with reachable pre-auth surfaces), and **Private** (internal services). The gating category is where the surprising results lived.

## Results across 25 projects (5M+ LOC, 17k+ configuration items)

- **11 of 11 gated projects** had code unintentionally reachable without authentication.
- In the gated cohort, **93 unnecessary pre-authentication surfaces** were found in default configurations, plus **37 locations** where code executed or state was recorded before authentication.
- **61 configuration combinations** silently weakened security controls; **162 undocumented configuration combinations** existed in total, of which **94 silently disabled controls** and **68 were internally inconsistent** (two settings that contradict each other, both "valid").
- A **hostname deny-list fail-open pattern** appeared in **4 projects**: with reverse-DNS lookups disabled, the server compared a hostname pattern against the client's IP string; the pattern could never match, so the deny rule never fired. The mechanism and its prerequisites are detailed below.

The consistent theme: the dangerous surfaces were not exotic. They were ordinary routes, default configs, and error paths that no review ever classified by *who* could reach them.

## The Claude skill: three passes, fresh contexts

The primary post describes **three sequential passes**. Each starts with an empty context window except for a short piece of context from the prior pass. Every pass inventories entry points and confirms findings with a **dynamic trace**, not static code presence alone.

1. **Default configuration** — find code reachable in the shipped default configuration but not used by intended default functionality. Design a gate, then run the project's own tests plus a black-box regression suite and require identical results to the baseline. Set aside any gate that would change non-default behavior for human review.
2. **Early reachability** — find security-sensitive, complex code that runs before a hard gate such as authentication, without victim interaction, or before a protocol state transition. Propose reordering the configuration check or adding a guard that enforces state ordering.
3. **Configuration interaction** — assess combinations that silently switch a security control off or degrade its efficacy. Propose rejecting the combination at configuration load; leave ambiguous gate changes to a human.

Two auxiliary techniques round out the methodology:

- **OSS-Scanner integration** — the attack-surface-reduction skill is being integrated *into* Anthropic's OSS-Scanner (the opt-in vulnerability-finding service for open source), so the methodology runs alongside the scanner's dependency and known-vuln data.
- **Runtime logs vs configuration comparison** — Anthropic also says Claude can compare runtime logs with configurations to find enabled functionality that should be disabled, such as unused parsers, legacy protocols, or dashboards.

## Why "reduce reachability" beats "patch vulnerabilities"

1. **Unknown-vuln coverage.** A pre-auth surface you removed reduces exposure to every vulnerability in its handler, known or not. A patch covers exactly one bug.
2. **Configuration space is the real surface.** The 162 undocumented combinations show why a secure default must be checked against realistic configuration space — and defaults drift through upgrades, migrations, and user edits.
3. **Test-encoded defaults.** The default-configuration pass requires identical project and black-box regression results. Gates that would alter non-default behavior are escalated rather than silently shipped.
4. **Human review where judgment is needed.** Ambiguous gates and changes to non-default behavior remain human decisions.

## Applying this to your own codebase

- Start with **method 1 on your default config** — the pre-auth inventory is the highest-value artifact and the cheapest to run.
- Treat **error paths as entry points**: 500 handlers that echo request data, deserializer exceptions that leak class names, and health endpoints that return internal state are all "pre-auth surfaces" in this framework.
- Run the **config-interaction pass before any "hardened default" release** — the 94 silently-disabling combinations pattern is exactly what a hardening PR misses.
- Keep the **regression-test artifact** even if you skip the AI passes: a test that asserts "this route requires auth" is cheap insurance against the next refactor.

## Full study numbers (verified against the original post)

The post (Chris Rohlf, Anthropic Frontier Red Team, published 2026-10-20) ran across **25 projects**: 10 Public, 11 Gated, 4 Private — over 5M LOC in C, C++, Java, PHP, and Python. Claude inventoried **17,000+ configuration options**, of which **3,842 were security-relevant**, and found **493 issues in total** across the three methods.

### Why the hostname deny-list fails open — the mechanism

The 4-project pattern is subtler than "check fails → allow":

1. An admin writes the access rule against a **hostname or wildcard pattern** instead of an IP address.
2. Whether the server ever learns the client's hostname depends on a **separate option controlling reverse-DNS lookups — which most projects had configured off**.
3. With lookups off, the server only has the client's IP and **compares the hostname pattern against that IP string as plain text**.
4. A hostname pattern can never match an IP string → the deny rule **never fires** → the list fails open.

Some of the affected projects document that hostname rules depend on DNS lookups being enabled; **none document that a deny-list written this way fails open**.

### Gate implementation details from the skill

- Every finding is confirmed by a **dynamic trace** of the program (not static presence alone).
- For default-configuration findings, the skill designs and implements the gate, then runs the **project's own test suite plus a black-box regression suite** and requires **results identical to the baseline**. Gates that change non-default configuration behavior are set aside for a human decision.

## OpenSSH case study from the primary post

- In **OpenSSH 10.4**, roughly **4,500 lines** of new/experimental ML-DSA-44 signature code were reachable by an unauthenticated client in a default `sshd`, even when the algorithm was excluded. That was about **16% of OpenSSH's pre-authentication code**; parsing and certificate CA verification happened before the configuration allow-list check.
- The **10.5** check still had two gaps: it compared the client's advertised algorithm with a different key-type string embedded in the key blob, and certificate CA signatures could be verified before the configured allow-list was consulted.
- The final changes shipped in **10.6**: encoded key types and certificate CA algorithms are checked against allow-lists **before deserialization or signature verification**. Anthropic says this removed roughly **one fifth** of the code that had been reachable unauthenticated, almost all of it ML-DSA-related.

## References

- [Attack Surface Reduction (Anthropic Research, original source)](https://www.anthropic.com/research/attack-surface-reduction)
- [Anthropic set Claude on 25 open-source projects and it found 493 flaws (The Next Web)](https://thenextweb.com/news/claude-attack-surface-reduction-493-issues-openssh) — full cohort numbers, hostname-deny-list mechanism, OSS-Scanner integration
- [Anthropic finds 94 cases where open-source projects drop security controls (Help Net Security)](https://www.helpnetsecurity.com/2026/10/22/anthropic-attack-surface-reduction-open-source/) — secondary coverage; OpenSSH 10.6 default changes
- Related KB notes: [[MCP Step-Up Authorization vs OAuth Incremental Authorization — What Actually Changes (Measured on Cloudflare)]] (scope-level reachability at the API boundary), [[How to Coordinate Multi-Agent AI Swarms Without Cloud Deadlocks — a Distributed Task Board MCP Server (AgentMesh)]] (orchestrating the kind of multi-pass agent workloads this skill uses)
