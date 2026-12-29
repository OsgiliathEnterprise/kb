---
title: Progress Bar for a Multi-Step Form
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/hiba_e/a-progress-bar-for-a-multi-step-form-3faa
date: '2026-12-29'
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Progress Bar for a Multi-Step Form

Use the native HTML `<progress>` element plus a visible text label such as “Step 2 of 4”. The label is important: people who do not notice the bar can still read the step position.

## HTML

```html
<progress id="form-progress" value="1" max="4" aria-labelledby="form-step">Step 1 of 4</progress>
<p id="form-step">Step 1 of 4</p>
```

`aria-labelledby` gives the bar an accessible name from the visible step label. The text inside `<progress>` is fallback content for older browsers, not a substitute for an accessible label.

## JavaScript

```javascript
// Numbers for a "Step 2 of 4" bar on a form split into steps.
function stepProgress(step, totalSteps) {
  if (!Number.isFinite(step) || !Number.isFinite(totalSteps)) {
    throw new TypeError("step and totalSteps must be finite numbers");
  }
  const safeTotal = Math.max(1, Math.floor(totalSteps));
  const safeStep = Math.min(Math.max(1, Math.floor(step)), safeTotal);
  return {
    step: safeStep,
    total: safeTotal,
    percent: Math.round((safeStep / safeTotal) * 100),
    label: "Step " + safeStep + " of " + safeTotal,
  };
}

function showProgress(bar, label, step, totalSteps) {
  const p = stepProgress(step, totalSteps);
  bar.value = p.step;
  bar.max = p.total;
  label.textContent = p.label;
}

if (typeof module !== "undefined") module.exports = { stepProgress, showProgress };
```

Update the native element and label when the form step changes:

```javascript
showProgress(
  document.getElementById("form-progress"),
  document.getElementById("form-step"),
  2,
  4
);
```

For `step = 2` and `totalSteps = 4`, `stepProgress` returns step 2, total 4, 50 percent, and the label `Step 2 of 4`.

## Practical caveats

- `<progress>` has an implicit `progressbar` role. Provide an accessible label with `aria-label`, `aria-labelledby`, or a `<label>` element, and keep a visible step heading such as “Delivery address”.
- HTML requires `max` to be greater than zero and `value` to be between zero and `max`. Assign both properties from the normalized result so `bar.max` and `bar.value` cannot disagree.
- Non-finite inputs throw a `TypeError`. Non-integer inputs are floored, steps are clamped to the valid range, and totals below one are clamped to one.
- Do not make the visual bar the only progress indicator; update the text label on every step change.

## Verification

- `stepProgress(2, 4)` produces `{ step: 2, total: 4, percent: 50, label: "Step 2 of 4" }`.
- `stepProgress(6, 4)` clamps to step 4; `stepProgress(2, 0)` clamps the total to 1.
- `stepProgress(NaN, 4)` and `stepProgress(2, Infinity)` throw `TypeError`.

## References

- [DEV.to: A Progress Bar for a Multi-Step Form](https://dev.to/hiba_e/a-progress-bar-for-a-multi-step-form-3faa)
- [MDN: `<progress>` HTML progress indicator element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/progress)
