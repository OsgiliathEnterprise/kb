---
title: Exact multi-bill splitting with integer parsing and BigInt largest remainder
diataxis: Tutorial
domain: programming
topic: algorithms
source: DEV.to Tech News
source_url: https://dev.to/nguyen_duy_daeb7eb07fb90f/exact-multi-bill-splitting-in-vanilla-js-bigint-largest-remainder-and-tie-breaker-rotation-3doi
date: '2026-12-29'
keywords:
- knowledge-base
- algorithms
- programming
- tutorials
---
# Exact multi-bill splitting with integer parsing and BigInt largest remainder

Splitting a bill with `Math.round(amount / people)` can lose or invent a minor unit. For weighted multi-bill calculators, floating-point parsing and fixed-index tie-breaking create additional errors. A robust implementation uses four invariants:

1. Parse amounts into integer minor units without `parseFloat` or binary floating-point arithmetic.
2. Compute each base share with floor division.
3. Distribute the leftover minor units by largest exact remainder.
4. Rotate tie-breakers across bills so one participant does not always receive the extra unit.

## 1. Parse without ambiguous decimal strings

Support explicit modes for zero-decimal currencies and two-decimal currencies. Validate the complete string, remove consistent grouping separators, and pad the fractional part to two digits. Reject ambiguous inputs instead of silently guessing their meaning.

For example, `600.000` can mean 600,000 in integer mode but is invalid in decimal mode, where a dot followed by three digits is treated as a grouping separator. `1.234,50` and `1,234.50` can both become 123450 minor units.

Keep the accepted range explicit. In the source implementation, integer items are capped at 500,000,000 whole units and decimal items at 50,000,000,000 minor units; both checks also require `Number.isSafeInteger`.

## 2. Allocate with the largest-remainder method

For amount `A`, weights `w[i]`, and total weight `T`, compute:

- Base share: `floor(A * w[i] / T)`
- Exact remainder: `(A * w[i]) mod T`
- Leftover: `A - sum(base shares)`

Give one minor unit to the `leftover` active participants with the largest remainders. Because every positive-weight participant receives a floor share, the leftover is smaller than the number of active participants. Zero-weight participants receive zero and never enter the remainder pool.

Use `BigInt` for the multiplication, division, and modulo so the remainder calculation does not inherit the 53-bit precision limit of JavaScript numbers.

```javascript
export function allocateShares(amountMinor, weights, priorBumps = []) {
  const totalWeight = weights.reduce((sum, w) => sum + w, 0);
  if (totalWeight <= 0) throw new Error("Total weight must be positive");

  const amountBig = BigInt(amountMinor);
  const totalBig = BigInt(totalWeight);
  const shares = [];
  const remainders = [];
  let sumBase = 0;

  for (let i = 0; i < weights.length; i++) {
    const w = weights[i];
    if (w <= 0) {
      shares.push(0);
      remainders.push(0n);
      continue;
    }
    const numerator = amountBig * BigInt(w);
    const base = Number(numerator / totalBig);
    shares.push(base);
    remainders.push(numerator % totalBig);
    sumBase += base;
  }

  const leftover = amountMinor - sumBase;
  const eligible = weights
    .map((w, i) => (w > 0 ? i : -1))
    .filter((i) => i >= 0)
    .sort((a, b) => {
      if (remainders[b] !== remainders[a]) {
        return remainders[b] > remainders[a] ? 1 : -1;
      }
      const bumpDiff = (priorBumps[a] || 0) - (priorBumps[b] || 0);
      return bumpDiff !== 0 ? bumpDiff : a - b;
    });

  for (let k = 0; k < leftover; k++) {
    shares[eligible[k]] += 1;
  }
  return { shares, adjusted: leftover > 0 };
}
```

## 3. Rotate ties across multiple bills

If three equal bills are each split equally three ways, every participant has the same remainder on every bill. Sorting only by array index would give the first participant the extra unit every time. Carry a `priorBumps` counter and prefer participants with fewer previous bumps when remainders tie.

## 4. Test the invariants

```javascript
import test from "node:test";
import assert from "node:assert/strict";

test("equal split preserves the total and rotates bumps", () => {
  assert.deepEqual(
    allocateShares(100_000, [1, 1, 1], [0, 0, 0]).shares,
    [33334, 33333, 33333],
  );
  assert.deepEqual(
    allocateShares(100_000, [1, 1, 1], [1, 0, 0]).shares,
    [33333, 33334, 33333],
  );
});

test("zero-weight participants are excluded", () => {
  const result = allocateShares(100, [0, 1, 1, 1], [0, 0, 0, 0]);
  assert.equal(result.shares[0], 0);
  assert.equal(result.shares.reduce((a, b) => a + b, 0), 100);
});
```

Also test ambiguous decimal strings, nonzero cents during mode switches, safe-integer limits, and the invariant `sum(shares) === amountMinor` across randomized weights.

## References

- [Original DEV.to tutorial — Exact Multi-Bill Splitting in Vanilla JS](https://dev.to/nguyen_duy_daeb7eb07fb90f/exact-multi-bill-splitting-in-vanilla-js-bigint-largest-remainder-and-tie-breaker-rotation-3doi)
