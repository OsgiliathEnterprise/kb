---
title: 'Mojo v1.3.0 in Code: enum, union, guard, Typed Exceptions and Lambda Inference'
diataxis: Example
domain: programming
topic: mojo
source: HackerNews
source_url: https://mojolang.org/releases/v1.3.0/
date: 2026-12-18
keywords:
- knowledge-base
- mojo
- programming
- examples
---
# Mojo v1.3.0 in Code: `enum`, `union`, `guard`, Typed Exceptions and Lambda Inference

Mojo v1.3.0 (2026-12-17) adds the algebraic-data-type trio (`enum`/`union`/`match`+`case`), a Rust/Swift-style `guard` statement, multiple typed `except` clauses checked at compile time, untyped `lambda` signatures, and **interior origins** in the standard library. Concrete, runnable forms of each:

## `enum` — fixed named cases

```mojo
enum Level(Writable):
    case low
    case high

def describe(level: Level) -> String:
    match level:
        case .low:
            return "low"
        case .high:
            return "high"

def main():
    print(describe(Level.low))
    print(describe(.high))  # `.case` shorthand where the type is known
```

## `union` — cases that carry data

```mojo
union Shape(Copyable):
    case empty()
    case rect(Int, Int)

def area(shape: Shape) -> Int:
    match shape:
        case .rect(w, h):
            return w * h
        case .empty():
            return 0

print(area(Shape.rect(2, 3)))  # 6
```

Caveats: `enum` and `union` are now **keywords** (rename identifiers or escape with `` `enum` ``); the desugaring (traits like `__Enum`/`__Union`, generated members, layout) is explicitly **unstable**.

## `guard` — early exit that keeps pattern bindings in scope

```mojo
guard x else:
    return          # else body must not fall through
# `x` is bound on the normal path, no extra indentation
```

Works on Boolean conditions and `case` patterns, and supports `comptime guard`. This is the Rust `let ... else` / Swift `guard case` analogue.

## Multiple typed exception handlers

```mojo
try:
    read_input()
    parse_input()
except IOError as error:
    recover_io(error)
except ParseError as error:
    report_parse_error(error)
except as error:          # final untyped catch-all
    report_other_error(error)
```

The compiler selects the first handler whose type accepts the raised error, **reports unhandled error types at compile time**, and warns about unreachable `except` clauses. Heterogeneous raised types unify to a common type or fall back to `Error`; non-unifiable sets are a compile error.

## Lambda type inference

```mojo
var list = [3, 1, 4, 2, 5]
sort(list, lambda (a, b): a > b)   # parameter/result types inferred

def apply(f: Some[def(Int, Int) -> Int]) -> Int:
    return f(1, 2)

var a = apply(lambda (x: Int, y): x + y)  # partially typed
var b = apply(lambda x, y: x + y)         # fully untyped, parens optional
var double = lambda (x: Int): x * 2       # result inferred as Int
```

## Interior origins (borrow-checking semantics change)

Standard library APIs now return references/spans/pointers tagged with **interior origins** — a reference that can be invalidated by mutation of the parent container:

```mojo
ref item = list[index]   # interior origin: points *into* the list buffer
list.append(value)       # may realloc + move items → `item` invalidated
```

Also: `ref` with a parametrically-mutable origin now promises **read-only** access (no spurious reference invalidation for borrows the body never mutates), and non-`Copyable` payloads can bind via `case .some(var value):` / `var (x, y) = (a^, b^)` without copies.

## Other notable changes

- Conditional types `A if c else B` refine to the selected arm inside `comptime if c:` / after `comptime assert c` — no `rebind` needed to call methods or return the arm's value.
- Variadic packs can mix arguments and unpacked packs: `show("[", *args, "]")`; unpacking the same pack twice into a `mut` pack arg is an aliasing error.
- New *Tour of Mojo* docs; rewritten Calling-Mojo-from-Python and C-interop pages; custom constraint error messages via `where <condition> else "message"`.
- Perf: big stdlib improvements and significantly faster compile times for heavily parameterized code.

**Upgrade note:** any code using `enum`/`union` as identifiers breaks at parse time until renamed or backticked — a source-breaking change to scan for before bumping.

## References

- [Mojo v1.3.0 release notes](https://mojolang.org/releases/v1.3.0/)
- [enum/union declaration reference](https://mojolang.org/docs/reference/enum-union-declarations/)
- [Compound statements: guard](https://mojolang.org/docs/reference/compound-statements/)
- [Tour of Mojo](https://mojolang.org/docs/manual/tour/)
