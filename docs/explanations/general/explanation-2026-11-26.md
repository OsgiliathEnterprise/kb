---
title: Daily News Digest — 2026-11-26
diataxis: Explanation
domain: news-digests
topic: ''
source: daily-news-digest
date: 2026-11-26
---
# 📰 Daily News Digest - 2026-11-26

Scanned 13 feeds, 25 unread articles.

## 🔴 P0 - Critical

### NFS2ROOT (CVE-2026-99362): 12-year-old pre-auth remote root in the Linux NFS server
A CVSS 9.8 heap overflow in in-kernel `nfsd`: one unauthenticated TCP connection to port 2049 writes 61 bytes past a kernel heap object (40 attacker-chosen), chained into a root shell. Every kernel since 3.16 (2014) serving NFSv4.1/4.2 is affected — file servers, NAS appliances, build farms, Kubernetes storage nodes. **Fixed in 6.12.117 / 6.18.61 / 7.3.2 / 7.4-rc1: patch, reboot, and firewall tcp/2049 until then.** KB note written.
Source: [OpenSec](https://opensec.in/blog/nfs2root-cve-2026-99362)

### Researcher calls out Ubuntu's slow patching of remote kernel RCEs
Hanno Böck (oss-security): NoisyTCP remote memory corruption (CVE-2026-99288, disclosed Nov 16) still unpatched on Ubuntu nine days later while other distros shipped fixes at disclosure time; AMD KVM host escape CVE-2026-99312 likewise unfixed, and an earlier TCP corruption (CVE-2026-98432) took weeks with active exploitation reported. He argues Ubuntu's strategy of backporting to an old kernel (7.0.0-44) instead of tracking recent kernel.org longterm releases (Debian stable: 6.12.118) is "hardly viable." Directly relevant while NFS2ROOT is unpatched in the wild.
Source: [oss-security](https://www.openwall.com/lists/oss-security/2026/11/25/9)

## 🟠 P1 - Important

### NYT warns freelance photographers not to update Photoshop over hidden AI features
The Times told freelancers the 2027 Photoshop update uses AI "in ways that may not be apparent" and can produce **metadata identifying photographs as AI-generated** — an acceptance risk for newsrooms. The November update adds the AI Assisted Editor toolbar, prompt-based editing, AI upscaling and recomposition. A notable precedent: a major publisher instructing contributors on tool versions because of AI provenance metadata.
Source: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1041227/the-new-york-times-warns-photographers-not-to-update-photoshop-over-ai-features)

### GitLab 19.6: Duo credits stretch up to 2x, scheduled agent automations, MCP governance
Released Nov 19: fewer model requests per Duo Agent Platform task (most teams get up to 2x the work per GitLab Credit; new customers have it, existing accounts transition Dec 18). Scheduled automations (beta, Premium/Ultimate) run agent flows on a 15-min-to-3-month cadence under scoped service accounts; per-tool MCP governance (Allow/Ask/Deny + audit) controls Cursor/Claude Code; ATR security triage presets GA for Ultimate; Rapid Diff MR load cut from 4.5s to 1.5s.
Source: [DEV.to](https://dev.to/mango7777/gitlab-196-cuts-ai-credit-costs-in-half-and-adds-scheduled-agent-automations-k2d)

### OpenAI silently "corrected" GPT-6.2 pricing — you'll hit usage limits 40% faster
OpenAI admits a launch billing mistake incorrectly discounted GPT-6.2 Astra and Sol; after the fix, the same work burns plan allowance **40% faster on Astra, 25% faster on Sol** (still cheaper than GPT-6/6.1). No retroactive charges; one banked reset for Go/Plus/Pro/Business. Takeaway: subscription "prices" are soft — effective rates moved ~40% overnight with a tweet.
Source: [OpenAI (Tibo on X)](https://twitter.com/thsottiaux/status/2125784147889393806)

### minipg: PostgreSQL as a single executable, no server to configure
A `.pgdb` directory *is* the database (data, config, credentials, Postgres version); `minipg app.pgdb` opens psql, auto-starting/stopping the server. It embeds Docker Hub's `postgres:18-alpine` and runs the real Postgres binaries directly on the host hypervisor via h9 with a Plan 9 kernel answering syscalls — no Linux boot, no VM image, no Docker. Static binary works in CI without /dev/kvm. Early: ~2x slower than native on the native backend; don't trust precious data yet.
Source: [minipg](https://progrium.github.io/minipg/)

### Chips and Cheese: Qualcomm's Oryon 3 reaches the top
Deep dive on the Snapdragon X2 Elite Extreme's third-gen in-house Oryon core: an inverted hybrid (P/"prime" cores outnumber E cores 2:1, unlike Intel), architecturally close to first-gen Oryon, now delivering CPU performance that challenges the best x86-64 — completing Qualcomm's decade-long phone-SoC-to-PC-marathon climb.
Source: [Chips and Cheese](https://chipsandcheese.com/p/qualcomms-oryon-3-reaches-the-top)

### Sandbox granularity is your isolation story, not the sandbox tech
Practitioner framework for agent code execution: **per-run** (strongest isolation, no state; fix slow setup with snapshots), **per-session** (state across turns, but a prompt injection in turn 3 can run in turn 7; watch idle billing), **per-user** (persists everything incl. planted artifacts and stale secrets; needs laptop-style hygiene). The one hard rule: never share a sandbox across users, and derive the user→sandbox mapping from authenticated identity, never client input.
Source: [DEV.to (sandscale)](https://dev.to/sandscale/one-sandbox-per-run-per-session-or-per-user-isolation-cost-and-state-trade-offs-1i8f)

## 🟡 P2 - Interesting

### "Latency doesn't lie": Jev is probably Qwen3.5-35B-A3B
Modaic reverse-engineered TypeSafe's System One judgment model Jev (which hides token counts and appears trained to conceal its identity) using p50–p99 latency fingerprints across ~10k requests, MoE economics, alignment probes, and 22 self-identification prompt variants — concluding Qwen3.5-35B-A3B is the most plausible sparse-MoE backbone. A neat template for model-provenance fingerprinting when vendors obfuscate.
Source: [Modaic](https://modaic.dev/blog/latency-doesnt-lie)

### Bare Metal Qwen: an LLM inference engine as its own OS
llm.asm's Phase 2 boots a custom kernel that runs Qwen Q8_0 inference with no OS underneath: hand-written AVX2+F16C/FMA INT8 kernels, 2 MiB huge-page identity mapping of guest RAM, SMP-parallel GQA attention. It **beats llama.cpp CPU Q8_0 at every thread count** (~135 tok/s decode at 16T) while staying bit-exact greedy-64/64 vs PyTorch FP32. Now with a live Proxmox VM demo on a Xeon with 2 GiB RAM.
Source: [GitHub](https://github.com/alesha-pro/llm.asm/tree/main/02-baremetal-os)

### A short Lean 4 proof of GRH for Dirichlet L-functions
A single-commit repo (447 stars) claiming a compact machine-checked Lean 4 proof of the Generalized Riemann Hypothesis for Dirichlet L-functions, circulating after Anthropic's longer GRH Lean effort. Worth watching whether it verifies against mathlib and how the community audits it — compactness claims in formal proofs deserve scrutiny.
Source: [GitHub](https://github.com/lsernau/grh-lean)

### Deploying a payphone on a tiny Pacific island for fun and zero profit
Nick vs Networking installs a Nortel Millennium payphone on Norfolk Island ("Free calls to Santa" style): U-Haul sourcing, baggage-allowance logistics, programming via `mm_manager` over a USB modem, and a merged PR adding non-NANP support. Charmingly anachronistic telecom engineering.
Source: [Nick vs Networking](https://nickvsnetworking.com/deploying-a-payphone-on-a-tiny-pacific-island-for-fun-and-zero-profit/)

### "A $950B day for one CEO": AI-bubble advice for developers
A dev.to opinion piece (unverified market claims — read skeptically) arguing: hype and tooling are separate, funding will get pickier, abstract your model calls so you can switch vendors, and skill at judging model output outlasts any hype cycle.
Source: [DEV.to](https://dev.to/imveersolanki/a-950b-day-for-one-ceo-what-the-ai-bubble-means-for-developers-mom)

## 🟢 P3 - Low (skim only)

- Pinwheel calculators, explained — [coredump.cx](https://blog.coredump.cx/p/how-did-pinwheel-calculators-work)
- Preserved UI style guides archive — [aresluna.org](https://aresluna.org/ui-style-guides/)
- See HTTP requests your script makes without changing it — [DEV.to](https://dev.to/yingtse/see-the-http-requests-your-script-makes-without-changing-it-57jb)
- Give Claude live Google results via MCP — [DEV.to](https://dev.to/datafluxor/how-i-gave-claude-live-google-results-with-an-mcp-server-2eoj)
- AI Overview / ChatGPT referrer analytics on own sites — [DEV.to](https://dev.to/posting-dude/how-to-appear-in-google-ai-overviews-what-i-can-actually-see-on-my-own-sites-556a)
- Cardmarket scraper past Cloudflare — [DEV.to](https://dev.to/burahan/cardmarket-scraper-in-python-every-card-in-a-set-price-trends-and-offers-past-cloudflare-34hk)
- Galaxy Bluetooth disconnects after firmware update — [DEV.to](https://dev.to/samfware/why-does-your-galaxys-bluetooth-keep-disconnecting-after-a-firmware-update-and-how-do-you-fix-it-19bo)
- 90-day campus placement plan — [DEV.to](https://dev.to/skills101india/how-to-prepare-for-campus-placements-in-90-days-2026-plan-for-freshers-4ibh)
- Propose only fixes, don't rewrite notes — [DEV.to](https://dev.to/kumagallium/propose-only-the-fixes-without-rewriting-someone-elses-note-4ija)
- 三丰云 free VPS review — [DEV.to](https://dev.to/yangshu114514/san-feng-yun-mian-fei-fu-wu-qi-shi-ce-mei-zhou-7tian-xu-30miao-que-ren-28k1)
- Tell HN: lots of Ask HNs again — [HN](https://news.ycombinator.com/item?id=50649864)
