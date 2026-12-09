---
title: 'The Intel 8087 Logarithm: Briggs'' Radix Method to CORDIC Pseudo-Division
  in Microcode'
diataxis: Explanation
domain: programming
topic: x86-architecture
source: HackerNews (Ken Shirriff's blog)
source_url: http://www.righto.com/2026/12/intel-8087-logarithm-microcode.html
date: 2026-12-09
keywords:
- knowledge-base
- x86-architecture
- programming
- explanations
---
# The Intel 8087 Logarithm: Briggs' Radix Method to CORDIC Pseudo-Division in Microcode

The 8087 floating-point coprocessor (1980, partner to the 8086) sped up floating-point work ~100×. Its two logarithm instructions (`FYL2X`, `FYL2XP1`) were its slowest and most complicated — a transcendental that must be *approximated*, implemented in ~1,648 micro-instructions. Ken Shirriff de-capped the die and reverse-engineered the microcode; the story traces the algorithm back to 1617 and debunks a Feynman origin myth.

## The 400-year algorithm lineage

The 8087's log descends from **Henry Briggs' radix method** (log tables 1617, *Arithmetica Logarithmica* 1624): decompose N into factors of the form `1+qᵢ/10ⁱ` (`2966.8205… ≈ 2966·1.00002·1.000007·1.0000006⋯`), then add the precomputed logs of the factors (`log(ABC)=logA+logB+logC`). Three traits recur in every descendant: **digit/bit-by-digit operation, easy multipliers, and a lookup table**.

- **1956 — Volder's CORDIC** ("COordinate Rotation DIgital Computer"), built for the B-58 Hustler's navigation: binary shifts+adds rotating a 2-D coordinate. Same three Briggs traits.
- **1962 — Meggitt (IBM England)**, *Pseudo Division and Pseudo Multiplication Processes*: factor into `1+10⁻ⁿ`, find factor multiplicities by **pseudo-division** (produces pseudo-quotient digits, e.g. `5.6 ≈ (1+1)²·(1+0.1)³·(1+0.01)⁵` → digits 2,3,5), then **pseudo-multiplication**: `2·ln(1+1)+3·ln(1+0.1)+5·ln(1+0.01) ≈ 1.72`. Reusing few factors kept tables small.
- **1964 — An Wang's patent** (US3402285A) on a base-10 shifts-and-adds log; his infringement suit against HP died when HP's lawyer forwarded Briggs' Latin tables: *"It looks like prior art to me."*
- **1968 — HP 9100A** ($4,900) fused Volder/MacMillan's CORDIC ("Athena") with the "Green Machine" hardware ideas; **1971 — Walther's** *A Unified Algorithm for Elementary Functions* (HP 2152A coprocessor) is the paper the 8087 designers cite for transcendentals — though the 8087's **log is NOT Walther's hyperbolic-arctangent form**; it is Meggitt's pseudo-division in base 2.
- **Feynman mythology**: Hillis' 1989 claim that Feynman invented the bitwise `∏(1+2⁻ᵏ)` log at Los Alamos is dubious — the IBM accounting machines there were *decimal*, Feynman preferred table lookup (he mocked a colleague's atan implementation), never mentioned it in his detailed Los Alamos writings or *Lectures on Physics*, and the algorithm was published decades before 1983 by then. Shirriff: "Briggs' algorithm" would be the accurate Wikipedia name.

## Why the algorithm was shaped this way: 8087 hardware constraints

- Add/subtract on the **69-bit integer adder**: fast (but each op = two micro-instructions — one loads the B register/configures, one drains the sum register; same two-step protocol for the **68-bit shifter**).
- Division ≈ a loop of 64 subtract+shift steps (slow); multiplication via Booth (2 bits/step, still slow); **multiply/divide by 2ⁱ is a fast shift** — hence shifts-and-adds algorithms.
- **Constant ROM holds only 42 constants** (14 log constants among them) — table size was a hard budget.
- Numbers computed internally as **80-bit "temporary reals"**: sign + 15-bit biased exponent (bias 16383) + 64-bit significand; `tmpC` is special — no sign/exponent/tag, 68-bit significand with **guard/round/sticky** bits.

## The microcoded algorithm (base-2 Meggitt)

Factors are `1+2⁻ᵏ`; precomputed constants `log₂(1+2⁻ᵏ)` live in ROM; applying a factor is a shift+add. Worked example for log₂(0.73) with 15 iterations: multiply the running product by `1+2⁻ⁱ`; if it exceeds 1, skip (quotient bit q=0), else keep (q=1). Summing the selected constants gives −log₂(x) (`0.454005` vs true `0.454032` — remainder still 0.999982). Four accuracy/performance tricks on top:

1. **Padé (rational-polynomial) approximation of the remainder** — 15 pseudo-division iterations only yield ~15 bits; Briggs used a linear approximation in the 1600s, the 8087 uses a ratio of polynomials.
2. **Sum smallest terms first**: quotient bits are generated largest-term-first, so they are buffered in a dedicated **16-bit CORDIC shift register**, then shifted out in reverse during pseudo-multiplication.
3. **Integer fixed-point + implicit scaling**: everything is integer math; constants (which halve each step) and the product are stored as `1−product`, each **scaled by 2ⁱ** to use all 67 bits of precision. Scaling factors are *not stored anywhere* — the algorithm's meaning depends on tracking them mentally, which is why it is so hard to explain.
4. **Data-dependent loop start**: if the argument is already near 1, early factors are skipped — one reason 8087 log latency is highly variable.

## The two log instructions

- **`FYL2X`** computes `y·log₂(x)`. Folding y in: (a) logs are usually multiplied anyway (base conversion), (b) multiplying *before* rounding gains precision (*The 8087 Primer*), (c) the internal multiply skips special-case code (a few cycles cheaper).
- **`FYL2XP1`** computes `y·log₂(x+1)` — not redundant: floating-point precision collapses near 1, so it is more accurate to pass a small `x` than a near-1 value to `FYL2X`. Range reduction compares the significand to **√2** (with an exact-√2 special case adding 0.5), and the near-1 path computes `x/(x+1)` via the integer divider.
- Cute encoding detail: the two opcodes differ only in **bit 3**, the "reverse" bit borrowed from sub/div's argument-swap circuitry — the microcode at `#1259` jumps on it to pick the FYL2X vs FYL2XP1 path.

## Takeaways

- Transcendental hardware is an **economics exercise**: every algorithmic choice (Meggitt over Walther, 14 ROM constants, reversed summation, implicit scaling) is a response to adder/shift/ROM costs.
- The Briggs→Volder/Meggitt→HP→Intel lineage shows "new" numeric algorithms are usually reformulations — worth remembering when evaluating novel "fast log" claims today.
- Textbook attribution ("Feynman's algorithm") can survive on second-hand, posthumous claims — check primary sources.

![8087 log pipeline: pseudo-division to Padé remainder](intel-8087-log-pipeline.svg)

## References

- [Inside the Intel 8087 chip: logarithm algorithms — Ken Shirriff (righto.com, Dec 2026)](http://www.righto.com/2026/12/intel-8087-logarithm-microcode.html)
- [Meggitt, "Pseudo Division and Pseudo Multiplication Processes", IBM J. Res. Dev. 1962](https://doi.org/10.1147/rd.62.0210)
- [Walther, "A Unified Algorithm for Elementary Functions" (1971)](https://www.ece.ucdavis.edu/~vojin/CLASSES/EPFL/Papers/21-Welther-El_funct.pdf)
- [An Wang's 1964 logarithm patent US3402285A](https://patents.google.com/patent/US3402285A)
- Related in this vault: [Who Is vfmaddrnd231pd? The Phantom FMA Instruction](explanation-phantom-fma-instruction-vfmaddrnd.md)
