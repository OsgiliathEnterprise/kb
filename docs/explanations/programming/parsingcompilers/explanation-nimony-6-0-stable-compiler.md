---
title: 'Nimony 6.0.0: stability guarantees and compiler design'
diataxis: Explanation
domain: programming
topic: parsing-compilers
source: HackerNews
source_url: https://nimony.org/version_6_0_0.html
date: 2026-12-31
keywords:
- knowledge-base
- parsing-compilers
- programming
- explanations
---
# Nimony 6.0.0: stability guarantees and compiler design

Nimony 6.0.0 is presented by its authors as the first stable release and as the final evolution of Nim. The important compatibility promise is narrow and useful: code that compiles with 6.0.0 keeps compiling with later releases in the 6 line. The project expects roughly quarterly releases, with 6.1 planned for 2027.

## What stability means in practice

The authors say they spent the preceding period fixing "accepts-invalid" bugs so that the compiler becomes strict before stable releases begin. Known holes can still be closed later, but when a fix would break code that compiles today, the project intends to provide warnings and a migration period rather than silently breaking builds.

This is a compatibility commitment about accepted programs, not a promise that every language feature is final or that all invalid programs are already rejected.

## Language and backend design

The announcement lists five central design changes:

- **Generics are checked where written.** A generic procedure is type-checked at its declaration so tools can reason about generic code.
- **Compiler plugins replace macros.** A type can carry a compiler plugin; the standard vector library uses one to compute vector expressions in place.
- **One concurrency system.** Nimony unifies the I/O-oriented async/await style and thread-oriented `spawn` style instead of requiring separate `Future[T]` and `await` approaches.
- **Index checks can be proven at compile time.** Nim 2 checks indexes at runtime; Nimony can prove them and remove those checks.
- **A native backend.** `nimony n` produces machine code directly instead of requiring an external C compiler.

The intended emphasis is hard-real-time embedded systems and game programming, while the language remains imperative and embraces mutable state.

## Concrete examples

Interrupt handlers are ordinary procedures with a compiler-checked attribute. Parameters, return values, and duplicate vector-table slots are compile errors.

```nim
import std/atomics

var ticks = 0

proc onTick {.interrupt: "SysTick".} =
  atomicInc ticks
```

The same compiler checks register use and condition flags in typed inline assembler. The article's 128-bit addition example shows why the carry flag matters: inserting `mul` between `add` and `adc` produces an error because `adc` no longer sees a carry set by the immediately preceding relevant instruction.

```nim
type Words = ptr UncheckedArray[uint64]

proc addq(d: var uint64; s: uint64) {.instruction: "add".}
proc adcq(d: var uint64; s: uint64) {.instruction: "adc".}

proc add128(r {.register: "rdi"}: Words; a {.register: "rsi"}: Words;
            b {.register: "rdx"}: Words) {.assembler.} =
  var x {.register: "rax"}: uint64
  x = a[0]
  addq(x, b[0])
  r[0] = x
  x = a[1]
  adcq(x, b[1])
  r[1] = x
```

## Reported measurements and development process

The authors report that a ported game's bot used 13% less CPU time with range types, within 1% of disabling checks, and that a clean build was 2.7 times faster with the native backend. These are source-reported results, not benchmarks independently reproduced in this run.

The release announcement also describes heavy AI assistance in bug fixing: more than 600 bugs fixed in the preceding month, 128 fuzzer-reported bugs, and over 1,500 LLM-reported bugs. The project says every line is reviewed by a human and that language design decisions remain human-controlled.

Related KB note: [JIT vs AOT compilation tradeoffs](explanation-jit-vs-aot-compilation-tradeoffs.md).

## References

- [Nimony: 6.0.0 release announcement](https://nimony.org/version_6_0_0.html)
- [Nimony 6.0.0 changelog](https://nimony.org/version_6_0_0-changelog.html)
- [Nimony download page](https://nimony.org/download.html)
