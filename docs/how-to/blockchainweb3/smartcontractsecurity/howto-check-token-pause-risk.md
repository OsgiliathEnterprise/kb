---
title: Check Whether a Token Contract Can Pause Trading
diataxis: How-to Guide
domain: blockchain-web3
topic: smart-contract-security
source: DEV.to Tech News
source_url: https://dev.to/tokenjury/how-to-check-if-a-token-contract-can-pause-trading-143k
date: 2026-12-28
keywords:
- knowledge-base
- smart-contract-security
- blockchain-web3
- how-to
---
# Check token pause and blacklist risk

A pause switch is only half of the risk question. You also need to know who can invoke it, what it affects, and whether the contract is a proxy.

## Four checks

1. **Look for switch fields.** A token-security API such as GoPlus may expose `transfer_pausable` and `is_blacklisted`. A zero reading for both, on a non-proxy contract, is useful evidence that this particular pause risk is absent.
2. **Check authority.** If a field is nonzero, inspect `owner_address` and privileged roles. A live owner or multisig may control the switch; a zero owner address needs further verification rather than being treated as proof that every pause function is inaccessible.
3. **Read the implementation.** Determine whether the switch stops trading, all transfers, or selected addresses. Check the pause variable, `transfer()` guards, exemptions, and implementation contract for proxies. Empty API fields on a proxy are not proof of safety.
4. **Review history.** Look for `Paused`, `TradingEnabled`, and `Blacklisted` events and prior use of the switch.

## Distinguish the failure modes

A honeypot usually blocks a particular buyer from selling; a contract pause can halt activity across every compatible wallet and DEX. An exchange halt applies only to that venue, and a chain halt is broader still. A blacklist targets addresses, while a pause can target everyone.

The source gives point-in-time examples: PEPE was reported with a zero owner, USDT with a live owner and minting capability, UNI and LINK without the checked switch fields, and USDC as a proxy with empty fields. These are illustrative static readings from December 28, 2026, not a current security verdict. The article is AI-assisted, so verify claims directly in contract source code and a block explorer before relying on them.

## References

- [Original checklist and examples](https://dev.to/tokenjury/how-to-check-if-a-token-contract-can-pause-trading-143k)
- [Related smart-contract security note](../../../explanations/blockchainweb3/smartcontractsecurity/explanation-zoltraak-sc-adversarial-smart-contract-detection.md)
