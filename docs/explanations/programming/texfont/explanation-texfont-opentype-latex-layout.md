---
title: 'TexFont: Typesetting LaTeX Through OpenType Layout Rules'
diataxis: Explanation
domain: programming
topic: texfont
source: HackerNews
source_url: https://theblazehen.github.io/texfont/
date: '2026-12-30'
keywords:
- knowledge-base
- texfont
- programming
- explanations
---
# TexFont: Typesetting LaTeX Through OpenType Layout Rules

TexFont is a font that typesets LaTeX as text is entered, without JavaScript. Copying rendered text returns the LaTeX source. It achieves this by extending OpenType substitution, positioning, and cursive-attachment rules rather than by invoking a separate LaTeX renderer.

![TexFont layout pipeline](texfont-layout-pipeline.svg)

## How the font represents math

1. **Replace character runs.** TexFont uses 158,816 font rules to recognize constructs such as `\frac`, pair braces and dollar signs up to seven levels deep, and mark numerators and denominators.
2. **Carry dimensions as invisible digits.** Each math component expands to visible glyphs plus invisible base-16 digit glyphs. Width is stored in 10-unit steps alongside height and depth; for example, an `a` of 43 units is represented as 430 font units.
3. **Add and subtract with carries.** Contextual lookup rules perform arithmetic on those digit glyphs. In the documented `a/b` example, comparing widths 43 and 35 sets the fraction bar to 43 units and centers `b` using the remaining 8-unit gap.
4. **Chain positions with cursive anchors.** Invisible move glyphs and cursive attachment lock each glyph's exit point to the next glyph's entry point, placing components in two dimensions.

The project includes a raw HarfBuzz trace for `$\frac{a}{b}$`: 53 changing lookups produce 17 output glyphs. This makes the layout process inspectable as font shaping rather than as hidden application code.

## Supported syntax and limits

Supported input includes inline and display math, fractions, binomials, square roots, sums, integrals, limits, common operators and accents, roughly 450 symbols, and matrix/alignment environments up to 10 columns by 20 rows. Outside math it handles selected sectioning, text-style, item, citation, and macro commands.

A formula must fit on one line. Wrapping in the middle of a formula, nesting beyond seven levels, or a closing dollar sign preceded by a space can leave source unchanged. `flatten.js` expands author macros, numbers sections and equations, fills references, and places paragraphs and equations on one line before loading a paper; figures are omitted except captions.

## Validation claims

The site reports that 75,142 of 75,148 formulas typeset correctly across 94 unseen arXiv papers and that output matched across four HarfBuzz versions and HarfRust. These are project-reported results, not independently reproduced measurements in this KB run. The one-line and nesting limits should be tested with the target documents before relying on the font for publication.

## References

- [TexFont project page and live examples](https://theblazehen.github.io/texfont/)
