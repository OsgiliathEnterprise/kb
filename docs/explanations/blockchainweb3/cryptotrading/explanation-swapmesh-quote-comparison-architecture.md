---
title: 'SwapMesh Quote Comparison: Aggregator Adapters, Normalization, and Benchmark
  Evidence'
diataxis: Explanation
domain: blockchain-web3
topic: crypto-trading
source: DEV.to Tech News / SwapMesh
source_url: https://dev.to/swapmesh/i-logged-511-same-pair-swap-quotes-from-wallets-vs-an-aggregator-heres-where-each-wins-366d
date: '2026-12-30'
keywords:
- knowledge-base
- crypto-trading
- blockchain-web3
- explanations
---
# SwapMesh Quote Comparison Architecture

The DEV.to article describes a quote-comparison service rather than a trading strategy. Its technical design has three parts: provider-specific Go adapters, a normalized quote model, and a comparison endpoint that returns executable routes with output amount, fees, ETA, and risk flags. A background process using `systemd` timers refreshes the normalized model every 30 minutes.

![SwapMesh quote comparison and benchmark workflow](explanation-swapmesh-quote-comparison-architecture.svg)

## Request and response flow

The article names `GET /v1/quotes/compare` as the comparison API. The conceptual flow is:

1. A caller supplies route and amount information.
2. Provider adapters obtain quotes from aggregators and direct-transfer providers.
3. The service normalizes the responses into a common quote model.
4. The comparison endpoint returns executable options and their fees, ETA, and risk flags.
5. A scheduled job refreshes the normalized quote history for later analysis.

This is an architecture description from the source; the repository linked by the article, `https://github.com/caoruister/swap`, returned HTTP 404 during this research run, so the implementation was not independently inspected.

## Benchmark method

The public benchmark page describes a manual wallet-capture method. A user opens a wallet separately, requests a quote for the same route and amount, and enters the displayed output. The comparator fetches SwapMesh's current wallet-signed and direct-transfer quotes; no wallet connection, address, or signature is requested by the comparator.

The page also documents a script-based capture workflow:

```bash
# 1. Write a capture worksheet (routes x amounts x wallets)
WORKSHEET_FILE=wallet-benchmark.tsv ./scripts/wallet-benchmark.sh

# 2. Fill wallet_amount_out in the worksheet, then submit rows
BASE_URL=https://swapmesh.best/api \
  BATCH_FILE=wallet-benchmark.tsv \
  ADMIN_TOKEN=... SUBMIT=1 \
  ./scripts/wallet-benchmark.sh

# Progress toward the 100-sample goal
BASE_URL=https://swapmesh.best/api SUMMARY=1 \
  ./scripts/wallet-benchmark.sh
```

The `ADMIN_TOKEN=...` value is a placeholder from the documentation, not a credential to reuse. Samples contain a generic wallet label, route, amount, observed outputs, provider names, and timestamp; the page says wallet addresses, account IDs, email addresses, and IP addresses are not stored with a sample.

## What the reported numbers do—and do not—prove

The DEV.to post reports 511 same-pair quotes and a 68% wallet-win rate across its sample. Those are **source-reported results**, not an independently reproduced benchmark. The benchmark page itself cautions that wallet quotes vary by account tier, region, default slippage, and selected network, and that manual captures are point-in-time observations.

Important interpretation rules:

- A positive difference means SwapMesh showed a higher output than the manually captured wallet quote for that observation.
- Observations with no executable comparison quote are recorded but excluded from averages.
- Provider-spread panels summarize recorded quote history, not necessarily the same manual wallet samples.
- A benchmark result is directional evidence, not a guarantee that every user will receive a better route.

## References

- [DEV.to article: wallet quotes versus SwapMesh aggregation](https://dev.to/swapmesh/i-logged-511-same-pair-swap-quotes-from-wallets-vs-an-aggregator-heres-where-each-wins-366d)
- [SwapMesh benchmark methodology](https://swapmesh.best/benchmark)
- [SwapMesh provider comparison](https://swapmesh.best/compare)
