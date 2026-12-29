---
title: Why CCXT Performance Differs Across Six Transpiled Languages
diataxis: Explanation
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News / CCXT
source_url: https://dev.to/ccxt/how-fast-is-ccxt-in-each-of-its-six-languages-we-measured-every-layer-3omk
date: 2026-12-28
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- explanations
---
# Why CCXT Performance Differs Across Six Transpiled Languages

CCXT ships one TypeScript trading API transpiled into JavaScript, Python, PHP, C#, Go, and Java. The benchmark separates network latency from offline parsing so that language choice can be evaluated without confusing the two.

## REST latency

Across 210 interleaved calls per language, the medians of the five non-PHP languages spanned **21 ms**. CCXT's own contribution was approximately **2–7 ms**, while network and runtime variation were larger. PHP's **222 ms median** was an implementation bug: its ReactPHP connector opened a fresh connection per request, repeatedly paying TCP and TLS handshake costs.

The methodology matters. Sequential per-language runs and a `fetch() - decode` timer produced misleading cross-language “network” spans. The authors instead used interleaved round-robin wall-clock measurements and raw HTTPS client controls; three instrumented spans were 14–17 ms below even a bare request, proving they did not represent wire time.

## Offline parsing

Parsing a synthetic 1,000-level order book produced these approximate results:

| Runtime | Parse time |
| --- | ---: |
| JavaScript | 0.44 ms |
| Java | 0.44 ms |
| Rust preview | 1.01 ms, normalized snapshot |
| PHP | 1.67 ms |
| Python | 2.20 ms |
| Go | 2.62 ms |
| C# | 2.77 ms |

Go's cost is distributed across dynamic `any`/`interface{}` values, runtime type switches, array appends, numeric coercion, and reflection in sorting. C# emits similar boxing and virtual dispatch. JavaScript and Java benefit from tracing JITs that specialize hot loops and eliminate much of the boxing cost. Thus “compiled” does not automatically mean faster for this transpiled dynamic code.

The Rust figure came from an unmerged branch and was normalized against a same-machine JavaScript reference; treat it as an early signal, not a peer benchmark. Reproduction commands include `node examples/benchmarks/run.mjs` and the language-specific commands under `examples/benchmarks/`.

## References

- [CCXT: How fast is CCXT in each of its six languages?](https://dev.to/ccxt/how-fast-is-ccxt-in-each-of-its-six-languages-we-measured-every-layer-3omk)
- [Original CCXT blog post](https://ccxt.com/blog/ccxt-performance-across-languages)
- [CCXT benchmark examples](https://github.com/ccxt/ccxt/tree/master/examples/benchmarks)
