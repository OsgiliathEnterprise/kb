---
title: 'Truss: A Programming Language Optimized for Agent-Written Software (Contracts,
  Providers, Proofs)'
diataxis: Explanation
domain: programming
topic: agent-first-languages
source: HackerNews
source_url: https://github.com/finiteloop/truss
date: 2026-12-03
keywords:
- knowledge-base
- agent-first-languages
- programming
- explanations
---
# Truss: A Programming Language Optimized for Agent-Written Software (Contracts, Providers, Proofs)

**Truss** ([github.com/finiteloop/truss](https://github.com/finiteloop/truss), Apache-2.0) is a prototype programming language from Bret Taylor built on one inverted assumption: the code is **not written by humans — it is written by AI agents**. Traditional languages optimize for human authoring ergonomics; Truss optimizes for what happens after the agent finishes:

| Traditional language | Truss |
| --- | --- |
| Optimize for human editing | Optimize for human **verification** |
| Optimize for convenience | Optimize for correctness |
| Minimize human authoring time | Spend tokens at authoring time to buy enduring correctness and performance |

That last row is the economic bet: a one-time token spend by an agent produces software with *enduring* robustness, so paying more at write-time is rational when the writer is free. Rust is "a small step in this direction" (compile-time memory safety = harder for humans to write, a great target for agents); Truss extends formal verification well beyond memory management. Taylor's stated view: most pre-AI software will be rewritten because it is imperfect, insecure, and slow.

## The core model: contracts, providers, proofs

The atomic unit of a Truss **package** is a **contract**: data structures and functions plus their *formally verified behaviors* — what they return, what memory they can access, what state they can change. A **provider** implements a contract and ships a `package.proof` evidence file alongside the implementation source:

```
library/collections/map/
  map.truss             # The Map contract
  package.truss         # Map dependencies
  inline/
    inline_map.truss    # InlineMap implementation of Map
    package.truss
    package.proof       # Evidence that InlineMap satisfies Map
  sorted/
    sorted_map.truss    # SortedMap implementation of Map
    package.truss
    package.proof
```

When your program uses `Map`, the compiler generates a proof of correctness **from the contract's claims alone**, without re-verifying each provider. Binding `Map` to a concrete provider (e.g. `InlineMap`) *validates* the shipped proof — a check roughly an order of magnitude faster than constructing the proof. This is what scales formal verification to large codebases: package authors spend as many tokens generating proofs as writing code, and dependents inherit the guarantee for free.

The verification chain has three links: (1) the provider proves it implements the contract; (2) the compiler proves its translation preserves the body's observable behavior; (3) a separate-compilation rule proves the guarantee survives linking against conforming implementations.

## A concrete example (from the README)

A package that replaces one element in a slice of `UInt64` and returns the overwritten value. The contract — note the buffer-overflow protection baked into the spec:

```truss
contract ReplaceElement {
    function replace(words: &mutable Slice<UInt64>, index: UInt64, value: UInt64) -> UInt64
        requires index < words.len
        ensures result == old(words[index])
            and snapshot(words) == update(old(snapshot(words)), index, value)
        terminates
        effects { read(words), write(words) }
}
```

The provider is plain code:

```truss
implementation InlineReplaceElement of ReplaceElement {
    function replace(words: &mutable Slice<UInt64>, index: UInt64, value: UInt64) -> UInt64 {
        let previous = words[index]
        words[index] = value
        previous
    }
}
```

Generate the conformance proof (emits `package.proof` next to the implementation):

```shell
truss proof update
```

Consume it by binding the contract to the provider:

```truss
package "hello-world" {
    requires ReplaceElement from "replace-element" version "1.0.0"
    bind ReplaceElement to provider "replace-element/inline" version "1.0.0"
}
```

## Tooling

| Command | Purpose |
| --- | --- |
| `truss run [package] [-- <args>...]` | Build for the host and run; args after `--` go to the program |
| `truss test [package] [--list \| --case <name> \| --affected]` | Run pinned test cases; `--affected` compares with the last complete passing run |
| `truss format [--check \| --stdout] <file.truss>...` | Format in place, check, or print |
| `truss verify [package] --image <executable>` | Independent Rust verifier re-checks selected linked code and host bindings in a self-hosted build against the pinned package |

The std library ships worked examples of what contracts can guarantee — e.g. **Sort** (sorting by one column keeps every key's original payload even when keys repeat) and **SHA-256**.

## Status and caveats

Explicitly a prototype: 9 commits at publication, ~700 GitHub stars, docs covering the language guide, compiler design, and standard library. The author frames it as "a conversation about the platforms we need to design" for agent-written software rather than a production toolchain. Whether proof generation by agents is actually cheap enough in practice — the entire economic thesis rests on that — is the open question to watch.

![Truss contract/provider/proof model](explanation-truss-agent-written-language-contract-proofs.svg)

## References

- [Truss repository (README, language guide, compiler design)](https://github.com/finiteloop/truss)
- [Truss getting-started chapter](https://github.com/finiteloop/truss/blob/main/docs/language/01-getting-started.md)
