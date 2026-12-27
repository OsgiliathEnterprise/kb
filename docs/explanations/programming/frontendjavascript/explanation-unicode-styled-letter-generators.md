---
title: How Unicode styled-letter generators work
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to
source_url: https://dev.to/walidar1991/como-funciona-um-gerador-de-letras-diferentes-unicode-por-baixo-dos-panos-3c11
date: '2026-12-24'
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# How Unicode styled-letter generators work

A “different letters” generator does not load a font or change CSS. It replaces each input character with a different Unicode code point that already has a similar appearance, such as `A` becoming `𝐀`, `𝒜`, `𝔸`, or `Ⓐ`.

Many mathematical alphanumeric blocks are contiguous, so conversion can be arithmetic. For example, the article uses these bold offsets:

```javascript
const negrito = { maiuscula: 0x1d400, minuscula: 0x1d41a, digito: 0x1d7ce };

function converter(texto, estilo) {
  return [...texto].map((caractere) => {
    if (caractere >= "A" && caractere <= "Z")
      return String.fromCodePoint(estilo.maiuscula + caractere.codePointAt(0) - 65);
    if (caractere >= "a" && caractere <= "z")
      return String.fromCodePoint(estilo.minuscula + caractere.codePointAt(0) - 97);
    if (caractere >= "0" && caractere <= "9")
      return String.fromCodePoint(estilo.digito + caractere.codePointAt(0) - 48);
    return caractere;
  }).join("");
}
```

Use `[...texto]` to iterate by code point. `split("")` operates on UTF-16 units and can break supplementary-plane characters such as mathematical alphanumerics into invalid halves.

## Exceptions and combining marks

Some expected positions are holes: `ℂ`, `ℍ`, `ℕ`, `ℙ`, `ℚ`, `ℝ`, and `ℤ` live in a different block. Circled alphanumerics have irregular coverage, while strikethrough and underline styles use combining marks such as U+0336 and U+0332 after the base character.

Portuguese is a special case: mathematical alphabets generally do not define accented letters such as `ã`, `ç`, and `õ`. The article offers three choices—strip the accent and convert the base, preserve the accented character, or decompose and add a combining mark—and recommends making that choice explicit and predictable.

NFKC normalization folds styled characters such as `𝐀` and `Ⓐ` back to `A`. That is useful for search and comparison but means styled text must not be used as a structured identifier. Unicode UAX #15 defines NFKC as compatibility decomposition followed by canonical composition and lists font and circled variants as compatibility equivalents. It also cautions that some compatibility characters carry semantic distinctions, so normalization should be a deliberate comparison step rather than a general rewrite of identifiers. Screen readers may also announce each character or handle combining marks poorly, so decorative output needs a plain-text accessible alternative. For example, copying uses `navigator.clipboard.writeText(resultado)`, which requires a secure context and can reject; provide a manual-selection fallback.

## References

- [DEV.to: Como funciona um gerador de letras diferentes: Unicode por baixo dos panos](https://dev.to/walidar1991/como-funciona-um-gerador-de-letras-diferentes-unicode-por-baixo-dos-panos-3c11)
- [Unicode UAX #15: Unicode Normalization Forms](https://www.unicode.org/reports/tr15/)
- [Unicode 18.0 chart: Mathematical Alphanumeric Symbols](https://www.unicode.org/charts/PDF/U1D400.pdf)
