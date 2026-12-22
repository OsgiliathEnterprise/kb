---
title: 'FSCSS 1.2.7: Color Ranges, Inline SVG Data URIs, and Safer Fallbacks'
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/fscss-ttr/fscss-127-hex-palettes-uri-svg-masks-and-a-pure-css-fan-graph-4fll
date: 2026-12-22
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# FSCSS 1.2.7: Color Ranges, Inline SVG Data URIs, and Safer Fallbacks

FSCSS 1.2.7 adds compile-time utilities for generating color lists, embedding inline SVG as data URIs, and selecting variable fallbacks. The release tag and examples were cross-checked against the project's GitHub release.

## Install

```bash
npm install fscss@1.2.7
```

For production CSS, the release recommends the CLI rather than the browser runtime:

```bash
fscss input.fscss output.css
```

## Generate a color range with `hex()`

```fscss
.hero {
  bg: linear-gradient(to left, hex(100 - 150, 8));
}

@arr colors[hex(200 - 250, 10)]

.box {
  bg: linear-gradient(90deg, @arr.colors!.list);
}
```

The modes are `even` (default), `jitter`, and `random`. The resulting array supports the normal FSCSS array operations such as `!.list`, `!.reverse`, `[]`, and `[n]`.

## Embed SVG with `uri()`

```fscss
.icon {
  size: 48px;
  background-image: url("uri(`<svg viewBox="0 0 24 24">
    <circle cx="12" cy="12" r="10" fill="#0af"/>
  </svg>`)");
}
```

`uri()` accepts backticks or quoted strings, adds `xmlns` when missing, resolves FSCSS variables inside the SVG, and produces a value suitable for `background-image` or `mask-image`.

## Use explicit fallbacks

```fscss
$brand: #0af;

.btn {
  color: $/brand || red;
  bg: $/missing || $/brand || black;
}
```

The first defined variable wins; otherwise the first literal is used. One declaration is emitted per property, avoiding duplicate declarations and leaked `$/missing` values.

## References

- [Original DEV.to article](https://dev.to/fscss-ttr/fscss-127-hex-palettes-uri-svg-masks-and-a-pure-css-fan-graph-4fll)
- [FSCSS v1.2.7 GitHub release](https://github.com/Figsh/xfscss/releases/tag/v1.2.7)
- [FSCSS utilities documentation](https://fscss.devtem.org/utilities)
