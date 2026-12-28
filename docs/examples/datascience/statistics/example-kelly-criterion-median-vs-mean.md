---
title: 'Kelly criterion: why mean wealth can rise while median wealth falls'
diataxis: Example
domain: data-science
topic: statistics
source: DEV.to Tech News
source_url: https://dev.to/ayratmurtazin/this-coin-wins-60-of-the-time-bet-40-per-flip-and-the-median-player-loses-45p7
date: '2026-12-27'
keywords:
- knowledge-base
- statistics
- data-science
- examples
---
# Kelly criterion: why mean wealth can rise while median wealth falls

A coin lands heads with probability 0.6. Each flip wins or loses the amount bet, and a player starts with $100 and makes 100 flips. With multiplicative wealth, a favorable expected value does not imply that the typical player benefits.

For bet fraction `f`, wealth after `H` heads is:

```text
W = 100 * (1 + f)^H * (1 - f)^(100 - H)
```

For an even-money game with `p = 0.6`, full Kelly is `p - (1 - p) = 0.20`. At `f = 0.40`, the typical 60-head/40-tail path leaves only:

```text
100 * 1.4^60 * 0.6^40 = $78.29
```

The expected value is much larger because rare winning paths dominate the average.

## Runnable standard-library simulation

This version uses only Python's standard library and was executed during research with a seed of 1 and 20,000 simulated players:

```python
import random
import statistics

rng = random.Random(1)
players, flips = 20_000, 100

for f in (0.10, 0.20, 0.40, 0.60):
    values = []
    for _ in range(players):
        heads = sum(rng.random() < 0.6 for _ in range(flips))
        values.append(100 * (1 + f) ** heads * (1 - f) ** (flips - heads))

    expected = 100 * (1 + 0.2 * f) ** flips
    median = statistics.median(values)
    lost = sum(value < 100 for value in values) / players
    print(f"{f:.0%} expected={expected:.0f} median={median:.2f} lost={lost:.1%}")
```

The executed output was:

```text
10% expected=724 median=450.05 lost=6.6%
20% expected=5050 median=748.99 lost=17.7%
40% expected=219976 median=78.29 lost=53.5%
60% expected=8352227 median=0.02 lost=91.1%
```

## Interpretation

- The **mean** measures the average across all paths, including a small number of extremely large winners.
- The **median** measures the typical path and can fall even while the mean rises.
- At double full Kelly (`f = 0.40`), the typical 60/40 outcome is below the starting $100.
- For investments, the source article uses `μ / σ²` as the Kelly leverage estimate and shows why estimated edges and drawdown definitions matter. Its simulations assume independent, stationary returns and free borrowing; real markets violate those assumptions.
- Kelly maximizes expected logarithmic wealth (long-run geometric growth), not expected arithmetic wealth. For even-money bets, `f = p - q`; fractional Kelly reduces exposure to parameter error but lowers growth.

This is an educational example, not investment advice.

![Mean versus median under multiplicative betting](kelly-median-vs-mean.svg)

## References

- [Original DEV.to article — This Coin Wins 60% of the Time. Bet 40% Per Flip and the Median Player Loses](https://dev.to/ayratmurtazin/this-coin-wins-60-of-the-time-bet-40-per-flip-and-the-median-player-loses-45p7)
- [Kelly criterion reference and formula](https://en.wikipedia.org/wiki/Kelly_criterion)

## Grounding
Cross-checked on 2026-12-28 against the source article and the Kelly criterion reference. The standard-library simulation was rerun on 2026-12-28 and matched the recorded output.
