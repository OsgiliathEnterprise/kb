---
title: Wax — Writing WebAssembly in a Rust-like Syntax (Tutorial)
diataxis: Tutorial
domain: programming
topic: webassembly
source: HackerNews
source_url: https://tarides.com/blog/2026-11-26-wax/
date: 2026-12-05
keywords:
- knowledge-base
- webassembly
- programming
- tutorials
---
# Wax — Writing WebAssembly in a Rust-like Syntax (Tutorial)

**Wax** is a Rust-like syntax for WebAssembly, written by Jérôme Vouillon (Tarides) and released as [ocsigen/wax](https://github.com/ocsigen/wax) under Apache-2.0. It compiles to exactly the same Wasm instructions as hand-written WAT — "what you write is what runs" — and ships a full toolchain (written in OCaml) that converts between Wax, Wasm's text format (WAT), and the binary format **in every direction**, plus type-checking and auto-formatting.

It grew out of `wasm_of_ocaml`, the OCaml-to-WebAssembly compiler: its runtime is nearly **27,000 lines of hand-written WebAssembly** (about fifty `.wat` files) implementing the primitives compiled OCaml code calls into — strings, polymorphic comparison, hashing, marshalling, effect handlers. WAT was designed so a tool could print a binary and a human could check it; it was never meant for someone to write twenty-seven thousand lines of it.

## Step 1: See one function in its three forms

A function that adds two numbers ships in the binary as seven bytes: `00 20 00 20 01 6a 0b`. Parameters count as **locals**: `local.get 0` and `local.get 1` read the arguments, the leading `00` says no extra locals are declared, `i32.add` adds two 32-bit integers, `0b` is `end`.

In the (folded) text format a disassembler prints:

```wat
(func $add (export "add") (param $x i32) (param $y i32) (result i32)
  (i32.add (local.get $x) (local.get $y)))
```

In Wax:

```wax
#[export = "add"]
fn add(x: i32, y: i32) -> i32 {
    x + y;
}
```

Compiling the Wax version gives those same seven bytes, byte for byte. The `#[export = "add"]` attribute is how Wax writes a Wasm export — what makes the function callable from outside the module (e.g. JavaScript) under the name `add`.

## Step 2: Learn the three core notations

Most of what you will meet in Wax code comes down to:

- `&t` is a reference to `t` that **cannot be null**; `&?t` one that **may be**.
- `e is &t` is a type test; `e as &t` a cast.
- Types are those of Wasm: `i32`, `i64`, `f32`, `f64`, and references.

The [WebAssembly GC proposal](https://github.com/WebAssembly/gc/blob/main/proposals/gc/Overview.md), now part of the standard, added structs, arrays, nullable references, subtyping, and downcasts, all managed by the engine's garbage collector — which lets wasm_of_ocaml represent OCaml values directly instead of as bytes in linear memory. It also makes WAT wordier: reading a struct field is `(struct.get $list $value (local.get $l))` in WAT but simply `l.value` in Wax. Both are the same two instructions (`local.get`, `struct.get`).

## Step 3: Walk a linked list and sum it

A complete function that walks a linked list and sums its values:

```wax
type list = { value: i32, next: &?list };

#[export = "sum"]
fn sum(l: &?list) -> i32 {
    let total: i32 = 0;
    while l is &list {
        total += l.value;
        l = l.next;
    }
    total;
}
```

Compile it to the text format with the toolchain:

```bash
wax sum.wax -f wat
```

and you get, among other things:

```wat
(type $list (struct (field $value i32) (field $next (ref null $list))))

(func $sum (export "sum") (param $l (ref null $list)) (result i32)
  (local $total i32)
  (local.set $total (i32.const 0))
  (loop $loop
    (if (ref.test (ref $list) (local.get $l))
      (then
        (local.set $total
          (i32.add (local.get $total)
            (struct.get $list $value (local.get $l))))
        (local.set $l (struct.get $list $next (local.get $l)))
        (br $loop))))
```

Notice how the `while l is &list` loop desugars into a `loop` + `if` + `ref.test` + `br` back to the top — exactly what you would have written by hand in WAT, with every variable read spelled out as a `local.get`.

## Step 4: Use the bidirectional toolchain

The toolchain converts Wax ↔ WAT ↔ binary in every direction, so it works both ways:

- **Writing**: author `.wax` files, emit standard Wasm binary or text.
- **Reading**: disassemble a compiler's output into Wax to understand what it actually did — the original motivation for wasm_of_ocaml maintainers working in S-expressions where every loop is a `loop` with a branch back to its start.

## Step 5: What the project looks like now (Dec 2026)

The original post covered v0.1.0 (July 2026). Since then the project has matured quickly — latest stable is **v0.3.0** (23 Oct 2026), with a rolling **edge** channel that rebuilds prebuilt binaries on every push to `main`. The current scope, per the repo README:

- **Full WebAssembly 3.0**: GC, exception handling, tail calls, multiple and 64-bit memories, SIMD — plus stack switching, threads, wide arithmetic, and branch hints on by default ([feature support matrix](https://ocsigen.org/wax/features.html)).
- **A toolchain, not just a compiler**: type checker with source context, formatter (`wax format`), validator (`wax check`), configurable lints (`-W`), conditional compilation (`-D`), and source maps for debugging generated Wasm in the browser. All 9 Wax↔WAT↔binary conversions work, including decompiling an arbitrary `.wasm` into readable Wax.
- **Editor support**: a VS Code extension (syntax highlighting, formatting, side-by-side compile/decompile previews, full language server), plus Neovim/Helix/Emacs via the `tree-sitter-wax` grammar and the built-in `wax lsp` server (diagnostics, hover, go-to-definition, rename, completion).
- **Browser playground**: [ocsigen.org/wax/playground.html](https://ocsigen.org/wax/playground.html) — type Wax, see WAT and diagnostics live, no install.

## When to reach for Wax

- You write WebAssembly by hand (runtime primitives, GC-heavy code).
- You want to read what your compiler emits in a familiar notation.
- You work with WasmGC structs/references, where WAT verbosity hurts most.

If you just compile high-level languages to Wasm and never touch the output, WAT/Wax won't change your day.

## Related notes
- [Bare wasm32 + C ABI Rust workspace](../../../explanations/programming/rust/explanation-bare-wasm32-c-abi-rust-workspace.md) — a different angle on hand-working with wasm targets

## References
- [Wax: A User-Friendly Syntax for WebAssembly (Tarides blog, Jérôme Vouillon)](https://tarides.com/blog/2026-11-26-wax/)
- [github.com/ocsigen/wax](https://github.com/ocsigen/wax)
- [Wax documentation](https://wax.ocsigen.org/)
- [WebAssembly GC proposal overview](https://github.com/WebAssembly/gc/blob/main/proposals/gc/Overview.md)
- [wasm_of_ocaml optimizations, earlier post (Feb 2026)](https://tarides.com/blog/2026-02-11-announcing-new-wasm-of-ocaml-optimisations/)
