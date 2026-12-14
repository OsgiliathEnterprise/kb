---
title: Daily News Digest — 2026-11-21
diataxis: Explanation
domain: news-digests
topic: ''
source: daily-news-digest
date: 2026-11-21
---
# 📰 Daily News Digest - 2026-11-21

Scanned 13 feeds, 18 unread articles.

## 🔴 P0 - Critical

### Serious cyberattack on Iceland's dominant web host 1984 — "well-funded attackers"
1984 ehf., which hosts a large share of all Icelandic websites plus email and DNS for tens of thousands of customers, shut down **all** services after a cyberattack its managing director calls unprecedented — executed "at a speed unlike anything anyone has ever heard of" and likely costing the attackers "tens of millions in AI costs." Front-end services were targeted; CERT-IS and the Icelandic Electronic Communications Office are investigating, with no confirmed attribution yet. A stark example of AI-accelerated attack tooling against critical hosting infrastructure.
Source: [RÚV.is](https://www.ruv.is/english/2026-11-20-serious-cyberattack-thought-backed-by-wealthy-operators-493411)

### SEC probes Nvidia over potential accounting issues; NVDA -14% in a brutal week
The US Securities and Exchange Commission is examining Nvidia's accounting practices, according to two people briefed on the matter (Reuters), adding legal woes to the already scandal-hit chipmaker. The news broke the same day Nasdaq logged its worst week since 2020, with the Dow and S&P 500 in correction territory; NVDA closed at $125.53, down 14.01%. Worth watching for knock-on effects across the AI hardware supply chain.
Source: [MarketScreener / Reuters](https://www.marketscreener.com/news/us-sec-s-nvidia-probe-is-examining-potential-accounting-issues-sources-say-ce785ed3dd8ff627)

## 🟠 P1 - Important

### Backblaze's new privacy policy (effective Dec 1) lists advertising among data uses
The updated Notice at Collection & Privacy Policy (effective December 1, 2026, replacing the April 2026 version) explicitly lists "support marketing and advertising," "supporting advertising and marketing activities," and "understand user behavior" as purposes for processing personal information, with a "Your Privacy Choices" / right-to-opt-out-of-targeted-advertising mechanism — the change driving the HN thread ("Backblaze now explicitly states selling your data for advertisement"; note the policy itself says advertising support/opt-out rather than literally "selling"). If you still use CBU or B2, worth reading past the headline.
Source: [Backblaze](https://www.backblaze.com/company/policy/privacy)

### CocoaPods trunk goes permanently read-only on 2 December — audit your Flutter/iOS apps
From Dec 2, 2026 no new pods or pod versions can be published: existing builds keep working, but security fixes and Apple-compat patches can no longer reach you through CocoaPods — a "slow freeze," not a crash. Firebase already left (13.0.0 is SPM-only; CocoaPods pinned at 12.19.x). The article gives a 10-minute audit: upgrade to Flutter ≥3.44, read the SPM plugin warnings, inspect `ios/Podfile.lock`, replace CocoaPods-only plugins, then `pod deintegrate` and remove Podfile/Pods/.symlinks. One CocoaPods-only plugin keeps the whole fallback alive — start now.
Source: [DEV.to](https://dev.to/israr-kundi/cocoapods-read-only-2-december-check-your-flutter-app-491b)

### Perplexity's "Computer" agent now works inside Chrome tabs
Perplexity Computer runs directly in Chromium browsers via its extension: hand a task from the side panel and watch it click through your tabs and tools. It caps a week of releases — Brain (self-improving personal skills from past sessions, Nov 19), Teammates/Multiagent on mobile (Nov 18), Multiagent + Orchestrator API for cross-model task splitting and provider routing (Nov 17). The browser is the new agent battleground, and an agent with your logins raises obvious security questions.
Source: [DEV.to / Fathom News](https://dev.to/fathomnews/perplexitys-ai-agent-can-now-do-tasks-across-your-chrome-tabs-d02)

## 🟡 P2 - Interesting

### Cilium HostFirewall is disabled by default — your nodes may be wide open
`hostFirewall.enabled` defaults to `false` in Cilium's Helm chart, so host-endpoint policies silently do nothing while pod policies look fine — broad node-to-node, management- and workload-network traffic remains. The walkthrough covers inventorying the node boundary, using audit mode as a *bounded* migration step (it doesn't survive agent restarts and isn't enforcement), the known first-enforcement reply-traffic drop, hostNetwork pod caveats, and out-of-band recovery before you firewall yourself out of the node.
Source: [DEV.to](https://dev.to/sorrelthorncroft/cilium-hostfirewall-guards-node-traffic-but-it-is-disabled-by-default-5fg0)

### IEEE Spectrum: provenance signals as the answer to deepfakes
Lucas Laursen reports on emerging authentication/provenance systems (content credentials, capture-time signing) that restore trust in visual recordings — the piece behind "I Don't Trust Visual Recordings Anymore. But One Day I Will Again." The author's own caveat: forensic analysis will still be needed for older hardware and situations where it isn't safe to embed origin clues.
Source: [IEEE Spectrum](https://spectrum.ieee.org/fighting-back-against-deep-fakes)

### Replacing a $1,200/yr fitment API with static JSON + an MCP server
A wheel store swapped three sequential proxied REST calls (600ms+ p95, vendor outages = dead storefront) for a ~13,000-vehicle minified JSON at the Cloudflare edge — smaller than one hero JPEG — plus an open-source MCP server exposing deterministic offset/backspacing/PCD calculators so LLMs stop hallucinating center bores. Good general pattern: deterministic data + deterministic math tools beat "ask the model" and recurring API rent. Limitations covered: trim/brake exceptions, niche catalogs, LCP impact.
Source: [DEV.to](https://dev.to/fatt/replacing-a-1200yr-wheel-fitment-api-with-a-static-json-file-and-an-mcp-server-107k)

## ⚪ P3 - Low (skipped in detail)

- Clojure will affect the way you think about programming (2017, Eli Bendersky — HN frontpage repost)
- Re: Riemann (borretti.me)
- One wallet, 108 launches in 9 hours: what a fee sweep actually proves (Solana, dev.to)
- Why my Solana buy bot shows a different amount than Solscan (dev.to)
- How to Tell Whether Your AI Launch Worked (dev.to)
- Clerk Review 2026: Auth for Modern SaaS Startups (dev.to)
- AI Didn't Just Get Smarter in November 2026: 5 Real-World Shifts (dev.to)
- Why does your Galaxy lose signal after a firmware update (dev.to)
- Passing Epic's Vendor Security Review: What to Prepare (dev.to)
- Generate salary slips for your whole team from one CSV (India, dev.to)
