---
title: How to Download Full CCXT OHLCV History Without Missing Pages
diataxis: How-to Guide
domain: blockchain-web3
topic: crypto-trading
source: DEV.to Tech News / CCXT
source_url: https://dev.to/ccxt/backtest-before-you-bet-pull-years-of-free-candles-from-any-exchange-27b4
date: 2026-12-28
keywords:
- knowledge-base
- crypto-trading
- blockchain-web3
- how-to
---
# How to Download Full CCXT OHLCV History Without Missing Pages

A single `fetchOHLCV` call returns only one page, commonly capped at 500–1,000 candles depending on the exchange. To download years of public candles, paginate from a start timestamp and advance `since` past the last candle received.

## Python example

```python
import ccxt

exchange = ccxt.binance({"enableRateLimit": True})
symbol = "BTC/USDT"
timeframe = "1d"
since = exchange.parse8601("2020-01-01T00:00:00Z")
all_candles = []

while True:
    previous_since = since
    candles = exchange.fetch_ohlcv(
        symbol, timeframe, since, 1000
    )
    if not candles:
        break

    all_candles.extend(candles)
    next_since = candles[-1][0] + 1  # 1 ms after the last candle
    if next_since <= previous_since:
        raise RuntimeError("Pagination made no progress; check exchange behavior")
    since = next_since

print(f"fetched {len(all_candles)} candles")
```

Do **not** stop merely because a page is short: an exchange can cap the response below the requested limit. Continue until an empty page or a no-progress guard stops the loop. The built-in rate limiter is enabled explicitly above; for large datasets, write rows to disk as you go rather than retaining every candle in memory.

Current CCXT exchange documentation also exposes `params.paginate` for some unified methods, including Binance `fetchOHLCV`. When true, CCXT calls the endpoint multiple times automatically; its default is false. Support is exchange- and method-specific, so check the relevant method documentation rather than assuming automatic pagination works everywhere. The unified parameters are `since` (earliest candle timestamp in milliseconds) and `limit` (maximum candles requested).

## Make the backtest honest

Downloading history does not make a strategy valid by itself. Check these four failure modes:

1. **Lookahead bias:** do not use a candle's close while that candle is still forming. Signals computed on candle N should execute at the open of N+1 at the earliest.
2. **Missing costs:** include taker fees and slippage on every fill; strategies whose edge is smaller than round-trip costs may have no economic edge.
3. **Unrealistic fills:** do not assume every limit order touches fills immediately when price reaches the level; queue position and adverse selection matter.
4. **Survivorship and overfitting:** test unseen assets and hold out an untouched time period. A strategy that works only for one parameter value is not robust evidence.

Compare against buy-and-hold, preserve an out-of-sample period, and only then use testnet/paper trading with `setSandboxMode(true)` where supported.

## References

- [CCXT: Backtest before you bet — pull years of free candles](https://dev.to/ccxt/backtest-before-you-bet-pull-years-of-free-candles-from-any-exchange-27b4)
- [Original CCXT blog post](https://ccxt.com/blog/backtest-before-you-bet)
- [CCXT: Seven mistakes crypto exchange API developers make](https://ccxt.com/blog/seven-mistakes-crypto-exchange-api-developers-make)
- [CCXT manual — unified API and pagination](https://docs.ccxt.com/docs/manual)
- [CCXT Binance API reference — `fetchOHLCV` parameters and `params.paginate`](https://docs.ccxt.com/docs/exchanges/binance#fetchohlcv)
- [CCXT base exchange source — rate-limiter defaults](https://github.com/ccxt/ccxt/blob/master/python/ccxt/base/exchange.py)
