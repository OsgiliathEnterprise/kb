---
title: 'Moonotype: Lua programs rendered by font glyph substitutions'
diataxis: Example
domain: programming
topic: frontend-javascript
source: HackerNews
source_url: https://moonotype.jross.dev/
date: '2026-12-26'
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Moonotype: Lua programs rendered by font glyph substitutions

Moonotype executes Lua without JavaScript. During browser text layout, the font's `calt` and `curs` OpenType features substitute glyphs. Each keystroke replays the whole program and changes the font shaping, so the visible result is produced by font layout rather than a JavaScript interpreter.

## Minimal CSS and Lua

```css
pre {
  font-family: Moonotype;
  font-feature-settings: "calt", "curs";
  letter-spacing: 0;
  white-space: pre;
}
```

```lua
print("Moonotype")
```

The manual's download page links to `moonotype.woff2`, approximately 628 KiB, from the latest GitHub release.

## Language subset and limits

The supported subset includes integers, strings, booleans and nil, arithmetic, comparisons, logic, local declarations, `if`, `while`, `repeat`, `for`, `do`, `break`, `print`, comments, functions with up to three arguments and three results, arrays, string join/compare/length, and part of the standard library. It is not full Lua: programs are one-liners, numbers are limited to ten digits, recursion depth to 16, arrays to 24 elements, string-join limited to 50 strings, and there is a fuel measured in spaces. Out-of-fuel errors add spaces to the program.

The manual demonstrates FizzBuzz, date calculations, and a virtual Brainfuck implementation. These examples explain the font-substitution mechanism rather than making Moonotype a production Lua runtime.

## Operational limits and licensing

- The repository describes the interpreter as OpenType GSUB glyph substitution, with no JavaScript or WebAssembly. Output is drawn without taking layout space; setting letter spacing disables contextual substitution, and dark backgrounds can use the font's second palette (`base-palette: 1`).
- HarfBuzz fuel is measured using trailing spaces, and the repository also documents a 20,224-step cap. These are implementation limits, not full Lua semantics.
- The repository code is MIT-licensed; the font is distributed under the SIL Open Font License 1.1 because it derives from JetBrains Mono.

## References

- [Moonotype manual and examples](https://moonotype.jross.dev/)
- [Moonotype repository and language details](https://github.com/Cherry/moonotype)
- [Moonotype font download (Cherry/moonotype)](https://github.com/Cherry/moonotype/releases/latest/download/moonotype.woff2)
- [Font license (SIL OFL 1.1)](https://github.com/Cherry/moonotype/blob/main/site/OFL.txt)
