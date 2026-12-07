---
title: 'What AI Math Is Like: The Sub-n-log-n Multiplication Algorithm and the Anatomy
  of Galactic Algorithms'
diataxis: Explanation
domain: programming
topic: algorithms
source: HackerNews
source_url: https://vitalik.eth.limo/general/2026/12/07/what_ai_math_is_like_a_look_into_the_sub-n-log-n_multiplication_algorithm.html
date: '2026-12-07'
keywords:
- knowledge-base
- algorithms
- programming
- explanations
---
# What AI Math Is Like: The Sub-n-log-n Multiplication Algorithm and the Anatomy of Galactic Algorithms

Vitalik Buterin's walkthrough of OpenAI's **sub-n·log(n) integer multiplication result** — published as **OpenAI math preprint #109, "Integer multiplication below n log n"** (dated 2026-09-23, publicly released 2026-10-06, claiming O(n·(log n)^(1−κ)) time for multiplying n-bit integers) is less about the algorithm's practical value — it is "galactic", with constants too large to matter — than about *what kind of mathematics AIs are producing*: legitimate constructions built from known building blocks, stacked so deep that no human could hold the whole structure in their head.

## The landscape this sits in

Recent AI algorithmic discoveries cited: sub-n-log-n integer multiplication (OpenAI), matrix multiplication in O(n^(9/4)) (Oct 2026), a disproven exponential time hypothesis, an Anthropic AI-discovered quasi-polynomial quantum attack on structured lattices, and a rumored **O(n^(1/3)) attack on elliptic curves** — the most-feared, because exponential-asymptotic problems are where better asymptotics can beat worse constants. Most results, though, are galactic: impressive asymptotics, irrelevant constant factors.

## Baseline: classic FFT-based multiplication, O(n·log(n)^(1+ε))

1. Split both integers into base-b digits (w digits each).
2. Choose a modulus m with **m > w·(b−1)²** so pointwise products never overflow (number-theoretic transform flavor).
3. FFT the digit vectors — reversibly converting them into a form where multiplication is point-by-point with no cross terms.
4. Multiply pointwise, inverse-FFT, read digits back applying carries.

Cost accounting: each FFT has width ≈ n·log(n) values (modulus needs ≈ log(n) bits), depth ≈ log(n), and modular multiplications are themselves O(log(n)^(1+ε)) → total **O(n·log(n)^(1+ε))**.

## The improvement stack (four layers of tensored structure)

**Layer 1 — CRT-shaped FFT.** Instead of power-of-two widths, use a width that is a **product of distinct primes** p1···pk. Reorder values into a k-dimensional hyper-rectangle at position (x mod p1, …, x mod pk), run a size-pi FFT along each axis, read back by the same rule → a valid FFT of the whole thing (each prime usable only once, so primes grow ~log(w) as width grows).

**Layer 2 — Rader/Bluestein sub-FFTs as NOT-matrix circuits.** Size-prime FFTs run via Rader's (and Bluestein's) algorithm: a mix of butterflies and diagonal multipliers, where the butterfly core is the **NOT matrix** — the 2×2 matrix that swaps (a,b) when applied twice.

**Layer 3 — tensor the dimensions together.** Run butterflies along k dimensions *simultaneously*; k concurrent dimension-steps become one **k-dimensional Walsh transform** (arrange 2^k values in a hypercube, apply NOT along one axis at a time). Now the whole problem is: compute a huge batch of Walshes *slightly* faster than O(N·log N).

**Layer 4 — the batched-Walsh savings trick.** Track each partially-Walshed hypercube's **type** (the paper's "frame"): which axes have been transformed. Rules that unlock the magic:

- A Walsh need not run 000…0 → 111…1; **any start type works if the end type is its exact complement**.
- Types can be **directions**, not just axes: pick direction vectors d_i, NOT pairs (x, x⊕d_i), requiring each d_i to have **odd weight** and every d_i∧d_j **even weight** ("orthonormal over F2"); weight-3-mod-4 directions use NOT⁻¹. Axis-parallel directions give only d options; weight-3 directions give ≈d³/6 — that surplus is the resource being exploited.
- For each (X,Y) pair, **shear** phases (adds/subtracts) move X into Y's position and vice versa. To avoid "going backwards" along a Walsh path, go-betweens split into **side wires** (never share a type with their X; they carry corrections) and only **d+1 center wires** (one per axis + one global) that carry compressed sums of ~d³/6 X-values and pay O(d²) "back-and-forth" type flips. Recovering one direction's value: ½(c1+c2+c3−c* ± sides), sides signed by intersection parity (0 axes → plus, 2 axes → minus).
- Borrowing wires whose value you don't know uses the standard **reversible-computing trick**: `y -= s; s += x; y += s; s -= x` leaves y += x, s untouched.
- A true swap (X,Y) → (−Y,X) needs **three shears**, so the construction is tensored into a *cube* of directions (D1×D2×D3), with fresh side wires per shear.
- **Recursion:** replace "dimension" with "bucket of dimensions" and "NOT" with "Walsh". A batch needing O(d^15) steps is done in O(d^15) − O(d^9) (one step shaved from each of ~d^9 (X,Y) pairs) plus linear work → **N Walshes in O(N·log(N)^(1−2^−182))**.

The tower diagram:

![Sub-n-log-n multiplication: the building-block tower](sub-nlogn-multiplication-tower.svg)

## Buterin's five lessons on AI mathematics

1. **No new lego bricks.** Every block is decades old — the meta-trick (decompose a super-linear computation into *fewer* super-linear parts plus lots of linear work) is exactly Karatsuba and Strassen.
2. **Complexity is the new resource.** Algorithm design = arranging a few hundred brick types; humans are limited by 5–9 objects in working memory, AI juggles thousands. The result "could have been invented" by a human given superhuman IQ, motivation, and 8720 years.
3. **Galacticness *is* the moving parts.** Each tower layer adds overhead (an obscure FFT chosen for tensorability, cube-inside-a-cube, mountains of additions to save one sub-Walsh). The same property that put it beyond human invention makes it impractical — same pattern as indistinguishability obfuscation towers.
4. **Diminishing returns.** Multiplication: O(n²) schoolbook → O(n·log(n)^(1+ε)) ~60 years ago → now O(n·log(n)^0.5+ε) galactic. Matrix mult: n³ → Strassen n^2.8 (the only useful one) → n^2.37 → AI leap to n^2.25, too galactic to run. The jump "smart student → human frontier" beats "human frontier → god math".
5. **Complexity may be an inverse Busy Beaver** — an incomputable infimum over algorithms, where better asymptotics hide at exponentially greater construction complexity; few "elegant" algorithms have appeared since 2000 even before AI.

**Crypto implications (his predictions):** P ≠ NP; few primitives get *fully* broken, many break **at current parameter settings** → expect parameter bumps and primitives outcompeted at new safety margins (he predicts hash-based signatures beat lattice-based on concrete efficiency). Exponential-asymptotic problems (factoring, ECDLP) are where AI breaks become non-galactic — the factoring precedent (trial division → quadratic sieve → GNFS, each gain smaller than the last) suggests a plausible, sub-dominant ladder for the rumored O(n^(1/3)) EC attack.

## References

- Vitalik Buterin, "What AI math is like: a look into the sub-n-log-n multiplication algorithm" (2026-12-07): [https://vitalik.eth.limo/general/2026/12/07/what_ai_math_is_like_a_look_into_the_sub-n-log-n_multiplication_algorithm.html](https://vitalik.eth.limo/general/2026/12/07/what_ai_math_is_like_a_look_into_the_sub-n-log-n_multiplication_algorithm.html)
- OpenAI preprint #109, "Integer multiplication below n log n" (dated 2026-09-23, released 2026-10-06): [https://github.com/openai/math/tree/main/preprints/Integer-multiplication-below-n-log-n-September-23-2026](https://github.com/openai/math/tree/main/preprints/Integer-multiplication-below-n-log-n-September-23-2026)
- OpenAI preprint, "Matrix multiplication nine-fourths" (Oct 2026): [https://github.com/openai/math/blob/main/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/README.md](https://github.com/openai/math/blob/main/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/README.md)
- Background on this author's FFT primer: [https://vitalik.eth.limo/general/2019/05/12/fft.html](https://vitalik.eth.limo/general/2019/05/12/fft.html)
- Rader's algorithm: [https://en.wikipedia.org/wiki/Rader%27s_FFT_algorithm](https://en.wikipedia.org/wiki/Rader%27s_FFT_algorithm)
- Bluestein's algorithm: [https://en.wikipedia.org/wiki/Bluestein%27s_FFT_algorithm](https://en.wikipedia.org/wiki/Bluestein%27s_FFT_algorithm)
- Related KB note: DFT foundations — see `data-science/signal-processing/explanation-discrete-fourier-transform-dft.md`
