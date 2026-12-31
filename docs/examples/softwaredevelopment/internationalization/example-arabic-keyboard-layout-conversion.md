---
title: Repair Wrongly Typed Arabic from a QWERTY Keyboard Layout
diataxis: Example
domain: software-development
topic: internationalization
source: DEV.to Tech News
source_url: https://dev.to/adawati_43/why-hgsghl-ugdl-is-arabic-the-keyboard-as-a-lookup-table-18an
date: 2026-12-31
keywords:
- knowledge-base
- internationalization
- software-development
- examples
---
# Repair Wrongly Typed Arabic from a QWERTY Keyboard Layout

Text such as `hgsghl ugd;l` can be Arabic typed while the keyboard layout was still set to English. The physical keys were correct; only the layout mapping was wrong. For the standard Arabic (101) layout, a lookup table repairs it:

```javascript
const pairs = [
  ['q','ض'], ['w','ص'], ['e','ث'], ['r','ق'], ['t','ف'], ['y','غ'],
  ['u','ع'], ['i','ه'], ['o','خ'], ['p','ح'], ['[','ج'], [']','د'],
  ['a','ش'], ['s','س'], ['d','ي'], ['f','ب'], ['g','ل'], ['h','ا'],
  ['j','ت'], ['k','ن'], ['l','م'], [';','ك'], ["'",'ط'],
  ['z','ئ'], ['x','ء'], ['c','ؤ'], ['v','ر'], ['b','لا'], ['n','ى'],
  ['m','ة'], [',','و'], ['.','ز'], ['/','ظ'], ['`','ذ']
];

const en2ar = Object.fromEntries(pairs);
const fix = (s) => [...s].map((ch) => en2ar[ch] ?? ch).join('');

fix('hgsghl ugd;l'); // "السلام عليكم"
```

Spaces, digits, and characters absent from the table pass through unchanged.

## Conversion traps

- **Reverse conversion is not symmetric.** Key `b` produces the two-character ligature `لا`, while the same ligature can also be produced by pressing `g` then `h`. A reverse converter must decide how to interpret that ambiguity.
- **Mixed text needs segmentation.** Converting an entire string can corrupt genuine Arabic words. Inspect which script dominates and convert only the wrongly typed segment.
- **Layouts differ.** The table is for standard Arabic (101), used by Windows and most Android keyboards; Apple layouts differ on some keys.
- **Shifted keys are separate mappings.** The source lists Shift+H → `أ`, Shift+Y → `إ`, Shift+N → `آ`, and Shift+? → `؟`; the table above covers unshifted keys only. The source's browser fixer says it runs locally and sends nothing anywhere, but that privacy claim was not independently audited.

## References

- [DEV.to article — Arabic keyboard as a lookup table](https://dev.to/adawati_43/why-hgsghl-ugdl-is-arabic-the-keyboard-as-a-lookup-table-18an)
- [Browser-based keyboard layout fixer](https://adawati.space/ar/keyboard-layout-fixer/)
