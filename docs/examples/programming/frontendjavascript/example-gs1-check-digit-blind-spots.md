---
title: Test GS1 check-digit error detection and blind spots
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/dealerstealer/your-barcode-check-digit-misses-1-in-9-swapped-digits-and-every-abc-typed-as-cba-23na
date: '2026-12-23'
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Test GS1 check-digit error detection and blind spots

EAN-13, UPC-A, EAN-8, and ITF-14 use related modulo-10 check digits with alternating weights 3 and 1, aligned from the right. The check digit makes the total divisible by 10. Because both weights are coprime with 10, every single-digit substitution changes the result and is detected. Transpositions are not all detected.

## Working example

The following JavaScript implements the article's check-digit function and validates complete codes:

```js
function gs1Check(body) {
  let sum = 0;
  for (let i = body.length - 1, weight = 3; i >= 0; i--, weight = 4 - weight) {
    sum += Number(body[i]) * weight;
  }
  return String((10 - (sum % 10)) % 10);
}

function isValidGs1(code) {
  return gs1Check(code.slice(0, -1)) === code.at(-1);
}

if (!isValidGs1("4006381333931") ||
    !isValidGs1("4006831333931") || // adjacent 3 <-> 8 swap: blind spot
    isValidGs1("4006381333932")) {
  throw new Error("GS1 assertion failed");
}
console.log("GS1 example assertions passed");
```

Run the example with Node.js:

```bash
node gs1-check-digit-example.js
```

## Verified error patterns

The original article reports a randomized experiment with 20,000 valid EAN-13 codes. Its EAN-13 results are:

| Test | Article-reported result |
| --- | --- |
| Single-digit substitutions | 0 passed out of 2,340,000 |
| Adjacent transpositions | 10.97% passed (23,719 undetected swaps) |
| Swaps two positions apart | 100% passed |

The adjacent transpositions that passed were the five unordered pairs `0↔5`, `1↔6`, `2↔7`, `3↔8`, and `4↔9`. For adjacent positions, the weighted-sum change is proportional to twice the digit difference; a difference of 5 changes it by a multiple of 10. Digits two positions apart have the same weight, so swapping them leaves the weighted sum unchanged.

I independently executed the same check-digit logic with Node.js 22 on 2026-12-23. A fresh randomized run confirmed that 0 of 2,340,000 single-digit substitutions passed, only the five difference-5 adjacent pairs passed, and every unequal two-position swap passed. The exact adjacent-swap denominator and count vary with the random sample; use a seeded PRNG when exact reproduction is required.

The article's separate 100,000-body test found **10,027 (10.0%)** that also satisfied the UPC-A check-digit condition when the first 11 digits were treated as a UPC body. An independent run likewise produced approximately 10%. This is a check-digit ambiguity test, not a full symbology or product-catalog validation.

![Diagram 1 — example-gs1-check-digit-blind-spots](example-gs1-check-digit-blind-spots-excalidraw-1.svg)

## API and data-quality implications

- Do not silently append a check digit to an ambiguous 12-digit input. A UPC-A code with a leading zero can also be read as an EAN-13 body; require an explicit identifier type or ask the user to disambiguate.
- A valid check digit is only a typo filter. Cross-check the product catalog, brand, or another field before accepting manual or OCR input.
- Prefer scanned barcodes over typed values where possible, and retain the original input when reporting validation errors.
- Test the validator with adjacent swaps, jumps two positions apart, and ambiguous lengths—not only single-digit substitutions.

## References

- [Original DEV.to article: barcode check-digit blind spots](https://dev.to/dealerstealer/your-barcode-check-digit-misses-1-in-9-swapped-digits-and-every-abc-typed-as-cba-23na)
- [GS1 General Specifications](https://ref.gs1.org/standards/genspecs/)
- [EAN-13 composition and check-digit calculation](https://en.wikipedia.org/wiki/EAN-13)
