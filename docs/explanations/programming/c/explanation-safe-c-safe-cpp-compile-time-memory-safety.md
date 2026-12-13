---
title: 'Safe C / Safe C++: A Compiler-Checked Subset That Keeps Your Build Intact'
diataxis: Explanation
domain: programming
topic: c
source: HackerNews
source_url: https://safe-c-project.github.io/
date: 2026-12-13
keywords:
- knowledge-base
- c
- programming
- explanations
---
# Safe C / Safe C++: A Compiler-Checked Subset That Keeps Your Build Intact

The **Safe C Project** ships two static checkers — `safec++` and `safecc` — that accept a **subset of ISO C/C++ whose memory safety can be proven at compile time**. The tagline is Stroustrup's: *"Within C++, there is a much smaller and cleaner language struggling to get out."* Safe C++ is that smaller language: the part a compiler can actually check.

This matters because it is a **different design point** from both Rust and the abandoned Safe C++ *extensions* proposal: it changes nothing about your toolchain and keeps ISO syntax, but enforces a subset instead of warning on the whole language.

## What the checker removes

The footguns become compile errors, each with a suggested fix:

- raw `new`/`delete`, pointer arithmetic, unchecked casts
- dangling references (references outliving what they point to)
- uses-after-move, unproven lifetimes/threads

Best practices normally enforced in code review — **RAII, `std::span` over pointer+length, no use-after-move** — are enforced by the tool instead. Most fixes are small rewrites into plain ISO C++:

```cpp
- int sum(const int *a, int n)
+ int sum(std::span<const int> a)
```

Errors name the safe alternative directly, so a person *or a coding agent* can fix them in one step:

```text
error: indexing a C array or raw pointer is not
allowed in Safe C++; use std::array, std::vector
or std::span, whose operator[] is checked
```

## Adoption model: CI-side check, one file at a time

The killer adoption feature is that it runs **next to** your existing build — nothing is at risk:

```text
your code (src/*.cpp) --> your compiler (gcc/clang/MSVC, as today) --> app.o, app.exe
                  \--> safec++ -fsyntax-only --> a list of errors, writes no files
```

- Checked and unchecked files **link together**; legacy code that cannot be checked yet is wrapped in `__unsafe { ... }` blocks and stays your review responsibility.
- For C, ownership annotations are **macros**, so files still build with any C compiler:

```c
char *_Owned buf = malloc(n);   /* _Owned, __counted_by are macros */
```

- Runtime cost is what Rust costs: lifetimes/moves/threads checked at compile time; at runtime only the bounds checks the compiler cannot prove away, plus traps for a few UB classes.

## Why trust the rules: proved, then attacked

| Evidence | Result |
| --- | --- |
| Formal proofs | **46/46 rules proved in Lean** |
| Real CVEs | **21/21 blocked** |
| NIST Juliet suite | **8,330 cases, none missed** |
| Library ports | **23 libraries ported** |

Early users report finding real bugs quickly (e.g. three bugs after a few hours of annotating C code with `safecc`).

## Positioning against the alternatives

- **Rust**: rewrite the world; Safe C/C++ keeps ISO syntax and incremental adoption via `__unsafe`.
- **Profiles (Stroustrup/Sutter)**: keep *all* of C++ and warn where they can; `-fsafe-cxx` keeps a *subset* and **guarantees** it.
- **Safe C++ extensions proposal**: the standards-track effort has effectively stalled (work ceased per its sponsor) — this project is the practical off-standards route.
- **Fil-C, Circle**: comparable subset approaches; the project publishes a comparison page.

## When to reach for it

- Legacy C/C++ codebases where a Rust rewrite is off the table but memory-safety CVE pressure is real (the `__unsafe` escape hatch makes brownfield adoption realistic).
- Teams wanting a **memory-safety gate in CI today** without touching compilers or build systems.
- AI-agent-assisted C/C++ work: error messages are crafted to be one-step fixable by an agent.

Watch-outs: it is a young project (subset coverage gaps, e.g. idioms that need rewriting), and adoption means learning ownership annotations in C (`_Owned`, `__counted_by`) even though they degrade to macros.

## References

- [Safe C and Safe C++: memory safety checked at compile time (project site)](https://safe-c-project.github.io/)
- [Safe C++ rules](https://safe-c-project.github.io/docs/safe-cxx-rules/)
- [Evidence: CVEs, Juliet, Lean proofs](https://safe-c-project.github.io/docs/evidence/)
- [safe-c-project/safe-c on GitHub](https://github.com/safe-c-project/safe-c)
- [Safe C++ proposal flames out (InfoWorld, on the abandoned standards route)](https://www.infoworld.com/article/4065702/safe-c-proposal-for-memory-safety-flames-out.html)
