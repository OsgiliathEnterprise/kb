---
title: Daily News Digest — 2026-11-24
diataxis: Explanation
domain: news-digests
topic: ''
source: daily-news-digest
date: 2026-11-24
---
# 📰 Daily News Digest - 2026-11-24

Scanned 13 feeds, 48 unread articles.

## 🔴 P0 - Critical

### Everest Forms file deletion is a recovery problem, not only a patch
Two CVEs in the WordPress Everest Forms plugin (CVE-2026-129024, CVE-2026-131750) allow file deletion — and the author's point is that patching alone misses the blast radius: deletion-attack CVEs need backup integrity checks, deletion-source forensics, and a recovery runbook, because the patch stops the bleeding but doesn't restore what's already gone. If you run Everest Forms on any WordPress site, update and audit uploads/backups today.
Source: [DEV.to](https://dev.to/jeffreyciend/everest-forms-file-deletion-is-a-recovery-problem-not-only-a-patch-38o9)

## 🟠 P1 - Important

### OpenAI + Cisco open-source Shirudo: eBPF shields for unpatched Linux
Shirudo (Japanese for "shield") is an open-source runtime that blocks exploitation of *running* Linux systems while patches are being built: a guardian agent generates targeted eBPF shields, tests them in monitor mode against real traffic and exploit replay, humans approve, shields load cryptographically signed through the eBPF verifier, and a TPM records what's loaded. The proof point: a Codex-generated shield blocked a Java4Shell exploit against a live Elasticsearch with no restart (Isovalent-controlled test). BSD-2 licensed; roadmap goal is shipping tested shields alongside CVE disclosures. KB note written.
Source: [OpenAI](https://openai.com/index/introducing-shirudo/)

### Kubernetes v1.38 sneak peek: two breaking changes to plan for before Dec 16
Release planned 2026-12-16. Breaking: (1) container runtimes must report the cgroup driver via the CRI `RuntimeConfig` RPC *before kubelet starts* — the kubelet `cgroupDriver` field is rejected unless the temporary `LegacyCgroupDriverFallback` gate is on, kubeadm drops its `systemd` default, and kubelet exits if it can't query the runtime; (2) on `LimitedSwap` nodes, pods with pod-level memory request == limit get **zero swap**, containers included. Also: `KUBECTL_REMOTE_COMMAND_WEBSOCKETS`/`KUBECTL_PORT_FORWARD_WEBSOCKETS` env vars removed, kuberc allowlist `name` field dropped, and kuberc/pod-level-resources/DRA-partitionable-devices go GA. KB note written with an upgrade checklist.
Source: [kubernetes.io blog](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek/)

### Z.ai GLM-5.4: the first production Loop Transformer
GLM-5.4 runs a shared block of 28 layers **twice** at inference — depth without extra parameters. The engineering: per-token gates keep residual norms stable across iterations, iteration 2 shares the first pass's KV cache plus a separate sliding window (keeping 1M-token context affordable), sparse attention indices are reused, and fused kernels cut memory traffic. Published 30B-scale results beat a same-size conventional transformer on math/science/long-context at ~10% more training compute with 10–14% fewer output tokens. The headline claim (750B rivals 2–3T models) has **no published full benchmarks** — treat as vendor claim. KB note written.
Source: [The New Stack](https://thenewstack.io/zai-glm54-loop-transformer/)

### Stalwart 1.2.0 is now a drop-in Microsoft Exchange replacement
The Rust mail suite now implements MAPI over HTTP, EWS, Exchange ActiveSync and Autodiscover in the AGPL community edition — classic Outlook keeps working, rules become Sieve at delivery, delegates become Stalwart shares. The timing is Microsoft's converging exits: Exchange 2016/19 support ended Oct 2025 (ESU ended Oct 2026), Subscription Edition is the last on-prem version, and EWS in Exchange Online starts switching off this month. Gaps to check before migrating: no public folders, no archive mailboxes, no NTLM/Kerberos. And beware the New Outlook IMAP loophole — it relays your credentials and mail through Microsoft's cloud, defeating the sovereignty argument. KB note written.
Source: [Stalwart blog](https://stalw.art/blog/microsoft-exchange-replacement/)

### Nvidia board reinstates Jensen Huang as CEO — and it's a national-security story
The board unanimously returned co-founder Jensen Huang to the CEO role; the stock jumped 30%+. But the scandal trail (Foreign Policy, Wired, Developpez) reports the woman at the center of the case that forced his earlier ouster was in contact with China's principal civilian intelligence agency, and Wired's reporting on insider skepticism plus a suspiciously well-timed Trump statement on prediction markets raises insider-information questions. The largest tech-governance story of the quarter; multiple feeds, business-press framing.
Source: [CNBC](https://www.cnbc.com/2026/11/23/nvidia-jensen-huang-ceo.html), [Foreign Policy](https://foreignpolicy.com/2026/11/23/jensen-huang-nvidia-return-ceo-national-security-scandal/)

### Nadella: VS Code lost relevance in six months to Claude Code
Satya Nadella admitted "what struck us" is how quickly VS Code's importance eroded as Claude Code surged — some developers stopped using the editor entirely. Strongest signal yet that the IDE is being displaced by the agent terminal; watch how quickly Copilot-in-the-editor strategies get repositioned.
Source: [Developpez](https://intelligence-artificielle.developpez.com/actu/389391/-Ce-qui-nous-a-frappes-Satya-Nadella-revele-que-VS-Code-a-perdu-de-son-importance-en-six-mois-en-raison-de-l-essor-fulgurant-de-Claude-Code-certains-developpeurs-ont-meme-cesse-de-l-utiliser/)

### AWS releases five open "Decider" decision models for agents
Strands Decider v2: five small open models specialized for single-pass agent decisions (routing, tool selection, pass/fail judgments) instead of full reasoning calls — the same "decision scorer" niche as GLiDE in our KB. Worth benchmarking against your current router.
Source: [The New Stack](https://thenewstack.io/aws-strands-decider-v2/)

### Anthropic ships Claude Ship: Claude approves routine pull requests
Anthropic's new workflow lets Claude auto-approve routine PRs under policy, pushing agent-mediated code review from suggestion to authority. The companion TNS piece — "If we stop reading the code, what do we read?" — is the honest counterpart on review-skill atrophy.
Source: [The New Stack](https://thenewstack.io/anthropic-claude-ship-approvals/)

## 🟡 P2 - Interesting

- **Ladybird browser hits alpha** — the independent engine from the SerenityOS team reaches alpha status. ([ladybird.org](https://ladybird.org/posts/alpha/))
- **GPUI gets its own repo** — Zed's GPU-accelerated UI framework extracted to `zed-industries/gpui`, now usable outside the editor. ([GitHub](https://github.com/zed-industries/gpui))
- **DeepMind AI agents cut quantum-computing verification costs 290-fold** with Lean-checkable proofs — agents that produce *checkable* work. ([The New Stack](https://thenewstack.io/deepmind-lean-quantum-verification/))
- **NariQ: Qwen3.8-27B at BF16-level quality in a 10 GB GGUF** — aggressive quantization keeping near-full precision on a 27B dense model. ([HuggingFace](https://huggingface.co/nari-labs/Qwen3.8-27B-NariQ-GGUF))
- **Anthropic math team claims VP ≠ VNP over every field** — a formal-math repo result (pre-verification caveat). ([GitHub](https://github.com/anthropics/formal-math/tree/main/vp-vnp))
- **"Latent Introspection": LLMs can detect prior concept injections** — models show internal signals when concepts were injected into their context. ([arXiv 2602.20031](https://arxiv.org/abs/2602.20031))
- **36,000+ native fan-out queries reveal how ChatGPT/Gemini actually search the web** — useful for GEO/SEO strategy. ([DEV.to](https://dev.to/innflows/how-chatgpt-and-gemini-actually-search-the-web-analyzing-36000-native-fan-out-queries-4ljb))
- **Google signs Blue Origin for orbital data centers** ("Project Suncatcher") — space-based AI compute moves from meme to contract. ([Developpez](https://cloud-computing.developpez.com/actu/389390/Google-signe-un-accord-avec-Blue-Origin-pour-mettre-en-orbite-des-centres-de-donnees-satellitaires-dans-le-cadre-du-Project-Suncatcher-pour-faire-fonctionner-des-systemes-d-IA-dans-l-espace/))
- **Kagi Mail public beta** — the privacy search engine enters personal email. ([Kagi blog](https://blog.kagi.com/kagi-mail-public-beta))
- **Palo Alto and Elastic acquire AI startups** — consolidation around enterprise AI trust/observability. ([The New Stack](https://thenewstack.io/palo-alto-applied-computer-elastic-honeyhive/))

## P3 (skipped in detail)

GTA 6 sales figures (45M/$4B in 4 days, entertainment); remaining Nvidia/Huang business-press cluster (4 more Wired/Developpez takes); LeCun tweet on Amodei OSS claims; EasyPost hiring post; boredom link site; dark-matter candidate review (Smithsonian); alcohol-vs-immunotherapy study (Science); iPod Nano 5G jailbreak; Arm research site shutdown notice; Flutter `expandable_panel` package promo; gamified-onboarding and dev-environment-cost listicles; "Power of GraphQL without GraphQL" landing page; Anthropic Riemann-hypothesis claim (covered 2026-11-23); presigned-URL PDF upload how-to (thin); AI video pipeline promo; "Gemini took the crown" model-comparison post; physical-AI system design essay; DZone AI procurement agent lessons; corporate watermark/DRM implementation post.
