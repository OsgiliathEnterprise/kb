---
title: 'Three Bugs in Anthropic''s Formally Verified Rattle Parser: What Correctness
  Proofs Can and Cannot Show'
diataxis: Explanation
domain: programming
topic: parsing-compilers
source: HackerNews / modulovalue.com
source_url: https://modulovalue.com/blog/bugs-in-a-verified-parser/
date: 2026-12-19
keywords:
- knowledge-base
- parsing-compilers
- programming
- explanations
---
# Three Bugs in Anthropic's Formally Verified Rattle Parser

Rattle is a Rust-like, dependently-typed language Anthropic released (Dec 2026) as a research preview, together with **AnTT**, the proof assistant (Cartesian cubical type theory with HITs) in which contracts and proofs are written. Functions carry `requires`/`ensures` contracts; formal semantics are defined on the compiler's **MIR**, and verified backends lower MIR to x86 while proving semantics preservation. Crucially, *the surface language has no defined semantics yet — the frontend that compiles source to MIR is trusted*. Its parser, however, is advertised as formally verified.

Modestas Valauskas (who works on specification-derived compiler development and previously found similar issues in Dart's parser and drift's SQLite parser) reported **three syntax bugs** — valid-looking programs that Rattle's verified parser falsely rejects.

## Why a "verified" parser can still have bugs

Rattle's correctness proof shows the parser **agrees with its specification**, where the specification is a grammar written as an executable program. The proof checks. But if the specification itself says something slightly different from what the authors intended, the parser is "correct" by definition while rejecting programs nobody meant to exclude. Valauskas likens this to the lion-hunting joke: *step inside the cage and define the rest of the world to be the inside of the cage — the lion is caught*. Each bug comes with a **control**: a program differing only in a few tokens that the parser accepts.

## The three bugs

### 1. A hint before a char literal breaks a match arm

```rattle
match c {
    #[allow(unreachable_patterns)]
    'a' => 1,   // falsely rejected
    _ => 0,
}

match n {
    #[allow(unreachable_patterns)]
    1 => 1,     // accepted — control
    _ => 0,
}
```

Hints (attributes like `#[allow(...)]`) are allowed before match arms, parameters, and statements, and are dropped. The parser checks every token of a hint for strays — and that check also inspects the token **right after** the closing `]`. If that following token is a string, char, or byte literal, the hint is refused and the file fails. Same hint, same position: accepted before `1`, rejected before `'a'`.

### 2. A trait named like a contract keyword breaks a declaration

```rattle
trait Shown: spec {}           // falsely rejected
trait Shown: spec + Sized {}   // accepted — control
```

The words `always`, `canceled`, `panics_only_if`, `spec`, and `total_if` start contract clauses but are ordinary identifiers elsewhere. After a bounds list the parser stops at such a word followed by `{` (so `-> impl Tr always {..}` parses). It does this **even after a trait's bounds**, where no contract clause can syntactically stand — so a supertrait named `spec` as the last bound kills the file.

### 3. A target clause after an impl-Traits return type

```rattle
fn f() -> impl Copy for "x86-64-v3" { .. } { 1 }  // falsely rejected
fn f() -> impl Copy ensures { .. } { 1 }          // accepted — control
fn f() -> u8 for "x86-64-v3" { .. } { 1 }         // accepted — control
```

Two constructs start with `for`: a higher-ranked bound (`for<'a> Fn(&'a u8)`) and a target clause (`for "x86-64-v3" { .. }`). After a bounds list, the parser takes **any** `for` as the start of another bound, so the target clause is misparsed. A lookahead for the `<` that must follow a bound's `for` would have disambiguated.

## Takeaways for verification and parser work

1. **Verification proves parser ≡ specification, not specification ≡ intent.** Grammar/bug hunting should target the specification itself, not just the implementation.
2. **Differential testing with minimal controls is effective**: each bug is a two-token diff between an accepted and a rejected program. Cheap to automate — generate token-level perturbations of accepted programs and hunt for unjustified rejections.
3. **Shared lookahead across syntactically distinct contexts** is a classic spec-bug source: disambiguation logic written for one position (return types, clause parsing) leaking into another (trait bounds) where it can't apply.
4. A trusted frontend (source → MIR) is exactly where these false rejections live: verified backends and MIR semantics don't help if the surface syntax gate is over-restrictive.

## References

- [Three bugs in Anthropic's verified Rattle parser (modulovalue.com)](https://modulovalue.com/blog/bugs-in-a-verified-parser/)
- [anthropics/rattle on GitHub](https://github.com/anthropics/rattle)
- [Dart SDK issue 64835 — comparable spec-level parser bug](https://github.com/dart-lang/sdk/issues/64835)
- [drift issue 3911 — SQLite parser spec bug](https://github.com/simolus3/drift/issues/3911)
