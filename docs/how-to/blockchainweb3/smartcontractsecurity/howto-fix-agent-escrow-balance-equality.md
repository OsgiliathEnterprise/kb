---
title: Fix Agent Escrow Balance Equality Checks
diataxis: How-to Guide
domain: blockchain-web3
topic: smart-contract-security
source: DEV.to Tech News
source_url: https://dev.to/kestrova/your-agents-escrow-checks-balance-price-one-wei-locks-it-forever-1m5
date: '2026-12-29'
keywords:
- knowledge-base
- smart-contract-security
- blockchain-web3
- how-to
---
# Fix Agent Escrow Balance Equality Checks

![Raw balance equality versus tracked deposits](howto-fix-agent-escrow-balance-equality.svg)

## Why `balance == price` can lock an escrow

In a minimal agent-job escrow, both funding and release checks can use strict equality:

```solidity
function isFunded() public view returns (bool) {
    return address(this).balance == price;
}

function release() external {
    require(delivered, "not delivered");
    require(address(this).balance == price, "balance changed");
    (bool ok, ) = agent.call{value: price}("");
    require(ok, "send failed");
}
```

`address(this).balance` is not controlled by the contract. An open `receive()` lets anyone send 1 wei, making the balance `price + 1`. Even without `receive()`, another contract can force ETH in with `selfdestruct` (which still moves its balance after EIP-6780), and block rewards can be pointed at the contract. Once the balance differs by one wei, `isFunded()` remains false and `markDelivered()` reverts; if the job was already delivered, `release()` reverts on `"balance changed"`. The payment can be stuck without any theft.

## Fix: count client deposits

Track what the client actually deposited and use `>=`, rather than asking the chain for the raw balance:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// Escrow for one job between a client and an AI agent, paid in ETH.
/// Tracks deposits itself instead of trusting address(this).balance.
contract AgentJobEscrowFixed {
    address public immutable client;
    address payable public immutable agent;
    uint256 public immutable price;
    uint256 public deposited;
    bool public delivered;
    bool public released;

    constructor(address payable agent_, uint256 price_) {
        client = msg.sender;
        agent = agent_;
        price = price_;
    }

    function fund() external payable {
        require(msg.sender == client, "only client");
        deposited += msg.value;
    }

    function isFunded() public view returns (bool) {
        return deposited >= price;
    }

    function markDelivered() external {
        require(msg.sender == client, "only client");
        require(isFunded(), "not funded");
        delivered = true;
    }

    function release() external {
        require(delivered && !released, "not releasable");
        released = true;
        (bool ok, ) = agent.call{value: price}("");
        require(ok, "send failed");
    }
}
```

The changes are:

1. `deposited` is the source of truth; only `fund()` from the client changes it.
2. `>=` means overfunding does not lock the job.
3. There is no open `receive()`, so plain transfers revert. Forced ETH can still arrive, but it no longer affects funding decisions.
4. `released` is set before the external call so `release()` pays once.

A production version would also refund `deposited - price` to the client and handle disputes and deadlines; those are deliberately omitted from this focused example. Test stray ETH, forced ETH, overfunding, duplicate release, and client/agent authorization before deploying.

## Static-analysis check and limits

The article's Kestrova preview example is:

```bash
curl -s -X POST https://kestrova-api.onrender.com/preview \
  -H 'content-type: application/json' \
  -d '{"sources": {"src/AgentJobEscrow.sol": "<contract source>"}}'
```

It reports the `incorrect-equality` detector for strict equality on balances or timestamps. The article also lists an MCP server at `https://kestrova-api.onrender.com/mcp` with `scan_solidity_preview`, a GitHub Action for changed `.sol` files, and `scan_contract_address_preview` for deployed contracts. Automated static analysis is not an audit: it catches known patterns and does not judge business logic. Contracts holding real money still need professional review.

## References

- [DEV.to: Your agent's escrow checks balance == price](https://dev.to/kestrova/your-agents-escrow-checks-balance-price-one-wei-locks-it-forever-1m5)
- [Kestrova free preview](https://kestrova.dev)
- [Kestrova Solidity scan GitHub Action](https://github.com/marketplace/actions/kestrova-solidity-scan)
