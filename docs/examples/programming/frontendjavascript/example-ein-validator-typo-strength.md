---
title: Measure identifier validation strength with typo mutations
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/dealerstealer/your-tax-id-validator-says-valid-for-a-us-ein-that-catches-0-of-81-typos-13id
date: '2026-12-23'
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Measure identifier validation strength with typo mutations

A US Employer Identification Number (EIN) has no check digit. A validator can confirm the nine-digit shape and formatting, but it cannot detect an arbitrary digit typo or prove that the identifier is registered. The [python-stdnum EIN documentation](https://arthurdejong.org/python-stdnum/doc/2.2/stdnum.us.ein) describes `validate()` as checking length, groups, and formatting.

The RSS article reports a broader `stdnum-js` experiment across 223 identifier types. Its selected EIN result is independently reproducible: a format-only EIN validator accepts all 81 single-digit mutations and all eight adjacent swaps of `123456789`.

## Working example

This self-contained Node.js example implements the mutation test without requiring the `stdnum` package:

```js
function formatOnlyEin(value) {
  const compact = value.replace(/\D/g, "");
  return /^\d{9}$/.test(compact) && /^\d{2}-?\d{7}$/.test(value);
}

function formatEin(compact) {
  return `${compact.slice(0, 2)}-${compact.slice(2)}`;
}

function mutationReport(validator, compact) {
  let singleCaught = 0;
  let singleTotal = 0;
  let adjacentPassed = 0;
  let adjacentTotal = 0;

  for (let i = 0; i < compact.length; i++) {
    for (let digit = 0; digit <= 9; digit++) {
      if (String(digit) === compact[i]) continue;
      const changed = compact.slice(0, i) + String(digit) + compact.slice(i + 1);
      singleTotal++;
      if (!validator(formatEin(changed))) singleCaught++;
    }
  }

  for (let i = 0; i < compact.length - 1; i++) {
    if (compact[i] === compact[i + 1]) continue;
    const swapped = compact.slice(0, i) + compact[i + 1] + compact[i] + compact.slice(i + 2);
    adjacentTotal++;
    if (validator(formatEin(swapped))) adjacentPassed++;
  }

  return { singleCaught, singleTotal, adjacentPassed, adjacentTotal };
}

const report = mutationReport(formatOnlyEin, "123456789");
console.log(report);
// { singleCaught: 0, singleTotal: 81, adjacentPassed: 8, adjacentTotal: 8 }
if (report.singleCaught !== 0 || report.singleTotal !== 81 ||
    report.adjacentPassed !== 8 || report.adjacentTotal !== 8) {
  throw new Error("EIN mutation report mismatch");
}
```

Run it with:

```bash
node identifier-validation-example.js
```

## Return the strength of the check

A boolean `valid: true` hides an important distinction between a checksum and a format check. A more useful API result is:

```json
{
  "input": "12-3456789",
  "valid": true,
  "type": "ein",
  "checkLevel": "format-only",
  "alsoMatches": ["ssn"]
}
```

Use `checkLevel` values such as `checksum`, `weak-checksum`, and `format-only` so callers can choose the appropriate response:

- For a format-only identifier, ask the user to confirm the value or perform an authoritative registration lookup.
- Preserve ambiguity when one value can match multiple identifier types; do not silently guess EIN versus SSN.
- Treat offline validation as a format or checksum check, not proof of identity, registration, or eligibility.

![Diagram 1 — example-ein-validator-typo-strength](example-ein-validator-typo-strength-excalidraw-1.svg)

## Verification and scope

Executed with Node.js 22 on 2026-12-23: the three example values `12-3456789`, `12-3456788`, and `12-3456780` were accepted; 0 of 81 single-digit mutations were rejected; all 8 adjacent swaps were accepted. The article's larger cross-country percentages were not independently rerun and should be treated as article-reported results.

## References

- [Original DEV.to article: Your tax ID validator says valid](https://dev.to/dealerstealer/your-tax-id-validator-says-valid-for-a-us-ein-that-catches-0-of-81-typos-13id)
- [stdnum-js repository](https://github.com/koblas/stdnum-js)
- [python-stdnum: US EIN validation](https://arthurdejong.org/python-stdnum/doc/2.2/stdnum.us.ein)
