---
title: Build Tabbed Product Details with ARIA Roles
diataxis: How-to Guide
domain: programming
topic: accessibility
source: hiba_e (DEV.to)
source_url: https://dev.to/hiba_e/building-tabbed-product-details-with-aria-roles-4fn2
date: '2026-12-29'
keywords:
- knowledge-base
- accessibility
- programming
- how-to
---
# Build Tabbed Product Details with ARIA Roles

For description, sizes, and delivery details, the ARIA tabs pattern lets screen readers identify the tabs and panels. Arrow keys move between tabs; Tab moves on to the content. Connect each tab to its panel with `aria-controls` and `aria-labelledby`, and keep selection state and visibility synchronized.

## Diagram

![ARIA tab and panel selection relationship](howto-aria-tabbed-product-details.svg)

## HTML structure

```html
<div role="tablist" aria-label="Product details">
  <button role="tab" id="tab-desc" aria-controls="panel-desc" aria-selected="true">Description</button>
  <button role="tab" id="tab-size" aria-controls="panel-size" aria-selected="false" tabindex="-1">Sizes</button>
  <button role="tab" id="tab-ship" aria-controls="panel-ship" aria-selected="false" tabindex="-1">Delivery</button>
</div>
<div role="tabpanel" id="panel-desc" aria-labelledby="tab-desc">Description content</div>
<div role="tabpanel" id="panel-size" aria-labelledby="tab-size" hidden>Sizes content</div>
<div role="tabpanel" id="panel-ship" aria-labelledby="tab-ship" hidden>Delivery content</div>
```

Only the selected tab is in the tab list's normal tab order. The other tabs use `tabindex="-1"`; the selected button's default button tab order is `0`. When selection changes, update both `aria-selected` and each panel's `hidden` property.

## Keyboard and selection behavior

```javascript
// Keyboard movement between tabs, following the ARIA tabs pattern.
function tabAfterKey(index, total, key) {
  switch (key) {
    case "ArrowRight": return (index + 1) % total;
    case "ArrowLeft": return (index - 1 + total) % total;
    case "Home": return 0;
    case "End": return total - 1;
    default: return null;
  }
}

function setUpTabs(tablist) {
  const tabs = [...tablist.querySelectorAll('[role="tab"]')];
  function select(i) {
    tabs.forEach((tab, n) => {
      const on = n === i;
      tab.setAttribute("aria-selected", String(on));
      tab.tabIndex = on ? 0 : -1;
      document.getElementById(tab.getAttribute("aria-controls")).hidden = !on;
    });
    tabs[i].focus();
  }
  tabs.forEach((tab, i) => tab.addEventListener("click", () => select(i)));
  tablist.addEventListener("keydown", (event) => {
    const current = tabs.indexOf(document.activeElement);
    const next = tabAfterKey(current, tabs.length, event.key);
    if (current >= 0 && next !== null) {
      event.preventDefault();
      select(next);
    }
  });
}

if (typeof module !== "undefined") module.exports = { tabAfterKey };
```

ArrowRight and ArrowLeft wrap around; Home selects the first tab and End selects the last. Other keys return `null` and are left alone. Clicking a tab calls the same selection function. The example updates `aria-selected`, `tabIndex`, and `hidden` together, then focuses the selected tab.

## Practical caveats

- Keep the selected tab at `tabindex="0"` and inactive tabs at `-1`, so Tab reaches the tab list once and then moves to the panel.
- Do not update `aria-selected` without also updating `hidden`; otherwise the announced state and visible content can disagree.
- Keys other than ArrowRight, ArrowLeft, Home, and End are intentionally ignored by this key mapper.
- If the details are short, consider showing all of them without tabs. Tabs hide content, and some visitors never click them.
- The snippets illustrate the pattern; this note does not claim a browser or screen-reader test was performed.

## References

- [DEV.to: Building Tabbed Product Details With ARIA Roles](https://dev.to/hiba_e/building-tabbed-product-details-with-aria-roles-4fn2)
- [W3C ARIA Authoring Practices: Tabs pattern](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/)
