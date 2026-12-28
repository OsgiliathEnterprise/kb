---
title: GPU JSON Parsing with Monoids and Parallel Prefix Scans
diataxis: Explanation
domain: programming
topic: parsing-compilers
source: HackerNews
source_url: http://chunkofcoal.com/posts/gpu-json/
date: '2026-12-27'
keywords:
- knowledge-base
- parsing-compilers
- programming
- explanations
---
# GPU JSON Parsing with Monoids and Parallel Prefix Scans

The source article turns JSON parsing into a parallel pipeline rather than assigning one sequential thread to the whole document. GPUs use SIMT: many threads execute the same shader over different input elements, so the parser first classifies each byte and then composes those classifications into useful prefix results.

## The parsing pipeline

The article proposes six stages:

1. Determine whether each byte is inside a string.
2. Identify token boundaries from neighboring bytes.
3. Compute each token's nesting depth.
4. Use that depth to find the enclosing array or object bracket.
5. Assemble the flat token tape.
6. Validate token relationships against the JSON grammar in RFC 8259.

The first stage is a deterministic finite-state problem with three states: `OUTSIDE`, `INSIDE`, and `ESCAPED`. A quote or backslash changes the state; other bytes preserve it.

## Why prefix scans help

A prefix sum is a prefix scan using addition. The Brent–Kung reduction tree computes partial sums in an up-sweep and propagates prefixes in a down-sweep. The article states the complexity as **O(n) total work** and **O(log n) parallel depth**.

The important generalization is a **monoid**: an associative binary operation plus an identity element. For example, integer addition has identity `0`, logical OR has identity `false`, and string concatenation has the empty string. Transition functions also form a monoid under composition, which lets the parser compose earlier and later byte transitions instead of running a sequential state machine.

![GPU JSON parsing and prefix-scan pipeline](gpu-json-prefix-scan.svg)

## The `pleasant` Rust API

The repository provides iterator-like operations for GPU compute pipelines:

```rust
let string_state = input
    .iter()
    .map(transition)
    .exclusive_prefix_scan(ComposeTransitions)
    .map(|prefix| prefix.from_outside);
```

`pleasant` compiles chained operations into compute shaders and can fuse operations to avoid materializing intermediate GPU buffers. `ComposeTransitions` implements the monoid identity and composition rules; the final map reads `prefix.from_outside` because the document starts outside a string.

## Limits and scope

- The cost of representing and composing transition functions grows with the state space; this example benefits from having only three states.
- This is part 1 of the series. Token-boundary detection and stream compaction are presented as later stages, not as completed in the extracted article.
- The article is an algorithm explanation, not a benchmark of production JSON parsers.

## References

- [JSON Huang: an algorithm for parsing JSON on GPUs, part 1](http://chunkofcoal.com/posts/gpu-json/)
- [pleasant: iterator-based GPU computing](https://github.com/friendlymatthew/pleasant)
- [Raph Levien: Stack, monoids, and prefix scans](https://raphlinus.github.io/gpu/2020/09/05/stack-monoid.html)
- [RFC 8259: JSON grammar](https://www.rfc-editor.org/rfc/rfc8259.html)
