---
title: 'Smart Contract Oracle Trust: The Five-Question Review Checklist'
diataxis: Explanation
domain: blockchain-web3
topic: oracle-security
source: DEV.to Tech News
source_url: https://dev.to/omarbaruzzo/your-smart-contract-trusts-one-number-it-did-not-compute-5bpo
date: '2026-12-08'
keywords:
- knowledge-base
- oracle-security
- blockchain-web3
- explanations
---
# Smart Contract Oracle Trust: The Five-Question Review Checklist

A smart contract is deterministic: same state + same inputs → same behavior, auditable line by line. **External values it reads — prices, rates, events — are outside that guarantee.** They arrive through an oracle: an input someone else controls, or that you control through your own off-chain service. The typical failure is **not a bug** — it is the logic doing exactly what it was written to do with a number that was wrong, stale, or moved on purpose.

## The five questions before go-live

For every external value the contract reads, answer all five. **A blank row is the first review finding, before anyone opens the Solidity files.**

| # | Question | Concrete control |
| --- | --- | --- |
| 1 | **Where does the number come from?** | Feed aggregated from independent sources. Prefer a **time-weighted value (TWAP)** over a spot price read from a single pool in the same transaction — a spot price can be moved by whoever trades against that pool in the same block (flash-loan-style manipulation). One source = one point of failure. |
| 2 | **How old is it?** | Feeds carry an `updatedAt` timestamp; the contract reads it and **rejects values older than the expected update interval**. A stale price on a quiet day looks exactly like a correct one. |
| 3 | **Is it plausible?** | Bound how far the value can move between two reads, or versus a second reference. Outside the bound → **halt the operation instead of settling**. A paused contract is an incident; a settlement on a wrong number is a loss. |
| 4 | **What happens when the feed fails?** | Pause, queue the operation, or route to a manual path — decided **in the design**, covered by a **test on a forked network**, not discovered in production. |
| 5 | **Who can change the oracle?** | The feed address / oracle signing key is an **admin permission**; govern it like an upgrade: multisig, timelock, an on-chain event emitted when it changes. |

## When the oracle is your own service

Often there is no third-party feed: a company service writes the FX rate it uses, a delivery status, or a warehouse reading on-chain. Then **the service is the oracle and the most critical component of the system**:

- its **signing key needs custody** (HSM/KMS, rotation policy);
- its **inputs need validation** before signing;
- its **writes need an append-only log checkable by someone outside the team**.

The contract can be perfect and still be exactly as trustworthy as that service — deterministic execution guarantees nothing about non-deterministic inputs.

## Reference implementation: Chainlink `AggregatorV3Interface`

Questions 2–4 have a canonical on-chain shape worth knowing, because most real incidents are integrations ignoring it. `latestRoundData()` returns five values — `(roundId, answer, startedAt, updatedAt, answeredInRound)` — and most tutorial-derived integrations destructure all five then use only `answer`. That *is* the footgun.

- **Push model:** a feed updates only when the off-chain price moves beyond the **deviation threshold** (e.g. ETH/USD mainnet: 0.5%) or the **heartbeat** timer fires (ETH/USD: 3600 s) — whichever comes first. Values are **per feed and per network**, published at data.chain.link, and can change: treat them as configuration to monitor, not constants to copy. A 40-minute-old answer is healthy on one feed and a failure on another.
- **Required checks before using `answer`:** `updatedAt != 0` (round incomplete), `updatedAt <= block.timestamp` (reject future timestamps), `block.timestamp - updatedAt <= maxAge` where `maxAge = that feed's heartbeat + small buffer`, and `answer > 0`. Set `maxAge` tighter than the heartbeat and you build a self-inflicted DoS on healthy data; looser and the check is theater.
- **`answeredInRound` is deprecated** — don't build freshness logic on it; same for `latestAnswer()` (no timestamp at all). **Never hardcode `decimals()` = 8** — it is per feed (some non-USD pairs use 18). Read through the **proxy**, never the raw aggregator (aggregators are upgradable behind it).
- **One heartbeat per feed:** reusing a single `heartbeatInterval` constant across multiple feeds is a repeated audit finding (e.g. JOJO on Sherlock: a 1 h feed and a 24 h feed checked with the same bound).
- **L2 addition:** on Optimism/Arbitrum-style L2s also gate on the **sequencer uptime feed** — after a sequencer outage, `latestRoundData()` returns pre-outage prices; require the uptime status is "up" plus a grace period.
- **Failure behavior:** the canonical case for question 4 done wrong is Venus/Blizz (2022, ~$19.5M): the LUNA/USD feed paused under extreme volatility, both protocols kept getting the last answer back and treated it as current. Options ranked: revert (simplest, but a revert storm during liquidations is itself a DoS vector), pause the specific operation, queue, or fall back to a second oracle. "Do nothing" is the only never-correct option.

## Review artifact

Produce one table per external value: `source | max age | plausibility bound | failure behaviour | who can change it`. If any cell is empty, the design is incomplete.

## References

- Original article: [Your smart contract trusts one number it did not compute (DEV.to)](https://dev.to/omarbaruzzo/your-smart-contract-trusts-one-number-it-did-not-compute-5bpo)
- Author's canonical post: [Five checks for every oracle your contract reads](https://www.omarbaruzzo.it/en/blog/oracolo-dello-smart-contract)
- Chainlink: [Using Data Feeds on EVM Chains](https://docs.chain.link/data-feeds/using-data-feeds) and [L2 sequencer feeds](https://docs.chain.link/data-feeds/l2-sequencer-feeds)
- Cyfrin: [Chainlink oracle DeFi attacks — stale-price findings (USSD, JOJO audits)](https://medium.com/cyfrin/chainlink-oracle-defi-attacks-93b6cb6541bf)
- Per-feed heartbeat/deviation lookup: [data.chain.link](https://data.chain.link)
