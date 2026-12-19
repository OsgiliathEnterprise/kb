---
title: 'Proofs for Free: How Typed Functional Languages Eliminate Whole Bug Classes'
diataxis: Explanation
domain: programming
topic: functional-programming
source: HackerNews
source_url: https://elm-lang.org/news/proofs-for-free
date: 2026-12-10
keywords:
- knowledge-base
- functional-programming
- programming
- explanations
---
# Proofs for Free: How Typed Functional Languages Eliminate Whole Bug Classes

Evan Czaplicki (creator of Elm), Dec 9 2026. The framing: there are three ways to write proofs about programs, and the third is the cheapest by far:

1. **Prove your program is wrong** — testing (proof-by-contradiction: hunt for a counter-example)
2. **Prove your program is right** — proof assistants (Lean, Rocq)
3. **Prove all programs ever written are correct** — language design (soundness, immutability, ...)

Rather than each developer constructing proofs, a **language author pays for the proofs once** and every user gets them free. This is the lineage of Robin Milner's ML (1973, built to develop proof tactics): OCaml, Haskell, Elm, Lean, Rocq — all "oriented towards provably correct programs", which is why they look different from the C family.

![Three proof approaches and the four free proofs](proofs-for-free-landscape.svg)

## The four landmark "proofs for free"

### 1. Type soundness (inferred in linear time)

The standard technique from *A Syntactic Approach to Type Soundness* (Wright & Cardelli) proves two properties:

- **Progress** — a well-typed program can always take one step
- **Preservation** — the next step is always another well-typed program

Together: the program can never run into unexpected data. This is why **Elm programs never crash** and TypeScript programs sometimes do. Two independent 1976 PhDs showed type inference for these systems runs in **linear time** — Elm still uses those exact techniques (Elm 0.19.4 compiles 850k lines from scratch in 1.8 s). If it compiles, you hold a proof that the program cannot go wrong at runtime.

### 2. Algebraic data types + exhaustiveness checking

`null` and `throw`/`catch` make absence-proofs very difficult. Hope (1980) introduced ADTs and exhaustiveness checking so the same ideas become **normal data**, subject to the soundness proof:

- nullable value → `Maybe` — no null pointer exceptions
- exception → `Result` — no uncaught exceptions

You may know ADTs as Rust `enum`, Elm custom types, Java/C# union types. Designing a type that admits exactly the N valid states (and no more) is a step further — the article calls that a **"proof for cheap"** rather than free, since you must design the type yourself ("types as sets").

### 3. Immutability

The formal name for "two seemingly independent functions mutating the same data" is **aliasing** — the source of most Heisenbugs, rampant in JS because promises/async-await plus accidental shared mutable state make it easy. Proving anything about aliasing statically is hard (high polynomial time). Elm sidesteps instead of proves: **all values are immutable, therefore every Elm program ever written is free of aliasing bugs**. Practical immutable data structures were developed over decades (Standard ML, OCaml, Haskell, Erlang; Okasaki's *Purely Functional Data Structures*, 1996). Note: JS is single-threaded but async/await introduces cooperative concurrency, so aliasing bites there too.

### 4. Managed effects

Every JS function can have arbitrary side effects (HTTP requests, fingerprinting), possibly constructed dynamically — so proving a JS package lacks malicious behavior requires auditing all execution paths. This is the formal reason JS supply-chain attacks ("package exfiltrates private keys in a patch release") are hard to rule out. Representing effects **as data** — `Cmd` and `Task` values, pioneered by *Imperative Functional Programming* (Launchbury, 1993) and made ergonomic by The Elm Architecture — gives a checkable guarantee: **this function has no side effects**. A security audit reduces to checking a package's API: if no function returns `Cmd`/`Task`, patch releases are much less risky. Consequence: third-party Elm packages must be written 100% in Elm — a single JS escape hatch would ruin the property.

## What the free proofs do *not* buy you

- **Testing** remains useful: it is easy to set up and finds real bugs — especially in languages with no free proofs — but per Dijkstra (1970): "Program testing can be used to show the presence of bugs, but never to show their absence."
- **Proof assistants** remain useful where elegant theorems exist (crypto: `input == decrypt (encrypt input)`; compiler correctness against an *obviously* correct reference evaluator). Two hard lessons from the article's Rocq seminar anecdote: (a) a true theorem is not necessarily the theorem you *wanted* to prove ("bank balances never go negative" is provable if the code silently clamps negatives to zero); (b) you must know the proof technique **up front** and structure code around it — adding mutable references to a language broke the elegant inductive proofs entirely.
- **System boundaries**: no language construct can prove an external DB or HTTP service correct; tests still carry that load.

## Community critique (HN, Dec 9 2026 — 146 points)

The main pushback is lexical: the article conflates **safety** ("bad thing X can never happen", progress/preservation) with **correctness** (the program computes the right answer). A function returning the wrong answer is perfectly type safe, and one commenter produced a crash inside pure Elm (`modBy 0` throws), puncturing "programs never crash" as marketing shorthand. The Curry–Howard framing: a type checker already checks proofs, but keeps type-checking decidable by restricting types to "boring" propositions; **dependent types** (Lean, Rocq — "Elm with way fancier types") put runtime values into types, at the cost of automatic inference. Practical gap acknowledged even by supporters: Elm lacks type classes / higher-kinded types, so effects are *banned* rather than *tracked* per-capability. Elm's author is extending the argument server-side with **Acadia**, aiming to carry the guarantees from database through to client.

## When to care

The argument is strongest exactly where today's notes about AI-generated code point: if a model writes your code, "proofs for free" shift verification from *reviewing every line* to *trusting the compiler's global invariant*. Whole categories (null, uncaught exceptions, aliasing, unauthorized effects) stop needing per-line human attention — the residual question becomes *what else do you want to prove?*

## References

- **Proofs for Free — Evan Czaplicki, elm-lang.org (Dec 9 2026)**: https://elm-lang.org/news/proofs-for-free
- **HN discussion (safety-vs-correctness critique, modBy 0 counterexample, Curry–Howard thread)**: https://news.ycombinator.com/item?id=50826406
- **A Syntactic Approach to Type Soundness (Wright & Cardelli)**: https://elm-lang.org/assets/papers/type-soundness.pdf
- **Hope: introducing ADTs + exhaustiveness (1980)**: https://elm-lang.org/assets/papers/hope.pdf
- **Imperative Functional Programming (Launchbury, 1993)**: https://elm-lang.org/assets/papers/imperative-fp.pdf
- **Purely Functional Data Structures (Okasaki, 1996)**: https://elm-lang.org/assets/papers/purely-functional-data-structures.pdf
- **Dijkstra, Notes on Structured Programming (1970)**: https://elm-lang.org/assets/papers/structured-programming.pdf
- **Types as sets (Elm guide)**: https://guide.elm-lang.org/appendix/types_as_sets
