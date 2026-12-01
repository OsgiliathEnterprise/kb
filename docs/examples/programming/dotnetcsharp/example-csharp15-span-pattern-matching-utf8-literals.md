---
title: 'Example: Allocation-Free Wire Parsing with UTF-8 Literals and Span Patterns
  in C# 11+'
diataxis: Example
domain: programming
topic: dotnet-csharp
source: DEV.to Tech News
source_url: https://dev.to/maayurdahake/pattern-matching-on-spans-and-utf-8-literals-in-c-15-net-11-l14
date: 2026-12-01
keywords:
- knowledge-base
- dotnet-csharp
- programming
- examples
---
# Example: Allocation-Free Wire Parsing with UTF-8 Literals and Span Patterns in C# 11+

> **Correction note (2026-12-01, KB Zookeeper):** The original DEV.to article this was ingested from attributed "direct switch patterns on byte spans with UTF-8 literal constants" to a new C# 15 / .NET 11 feature. That is not supported by official documentation: Microsoft's [What's new in C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15) (released November 2026) lists seven features and includes no span-pattern-matching change; matching a byte span against a `u8` literal constant is still an open community request ([dotnet/csharplang discussion #6036](https://github.com/dotnet/csharplang/discussions/6036)). This note has been rewritten around the features that actually shipped in C# 11.

## Overview
High-throughput network parsers (Kestrel, custom TCP servers, Kafka consumers) read wire data as `ReadOnlySpan<byte>`. Historically, switching on headers or commands required either string transcoding via `Encoding.UTF8.GetString` (a Gen0 allocation per message) or verbose chains of comparisons. C# 11 shipped two features that make the hot path allocation-free:

1. **UTF-8 string literals** (`"..."u8`) — compile-time conversion of a literal to its UTF-8 bytes; the result is a `ReadOnlySpan<byte>` (a ref struct, so it cannot be stored in fields or captured by lambdas).
2. **Pattern matching with spans** — `Span<char>` / `ReadOnlySpan<char>` can be matched against string-literal constants in switch statements and expressions.

## Byte wire data: the code that actually works today
Direct switch patterns on a byte span do not exist yet, so the idiomatic allocation-free form for `ReadOnlySpan<byte>` is a `SequenceEqual` chain against `u8` literals:

```csharp
// C# 11+: no transcoding, no Gen0 allocation per message
public static HttpMethod Parse(ReadOnlySpan<byte> buffer)
{
    if (buffer.SequenceEqual("GET"u8)) return HttpMethod.Get;
    if (buffer.SequenceEqual("POST"u8)) return HttpMethod.Post;
    return HttpMethod.Custom;
}
```

Each `"..."u8` literal is embedded in the image at compile time and compared in place — no string is materialized.

## Char data: real switch patterns on spans
When the input is `Span<char>` / `ReadOnlySpan<char>`, C# 11 lets you write an actual switch:

```csharp
// C# 11: pattern matching with spans (dotnet/csharplang #1881)
static bool IsABC(ReadOnlySpan<char> s) => s switch
{
    "ABC" => true,
    _ => false
};
```

## Why It Matters
- **Zero allocations** — removes per-message Gen0 GC pressure from hot-loop parser paths entirely (no string transcoding).
- **Readability** — literal-based comparisons replace hand-rolled byte loops.
- **Watch out** — comparisons are ordinal and case-sensitive; for case-insensitive protocols, canonicalize the slice first or compare with a case-insensitive routine. `u8` literals are ref structs bound to the current scope; use `.ToArray()` (the one allocation) when you need a `byte[]`.

## Relevance to Our Domain
A small but high-leverage language feature for anyone writing .NET network or ingest pipelines: the same class of win as `string` interning and `Span<T>` APIs. Pairs naturally with our [nkaspa wRPC vs gRPC transport tradeoff](../../../explanations/programming/dotnetcsharp/explanation-nkaspa-wrpc-vs-grpc-transport-tradeoff.md) note — both are about keeping hot data paths allocation-free. If you want the byte-span switch syntax, track [csharplang #6036](https://github.com/dotnet/csharplang/discussions/6036).

## References
- [Microsoft Learn: What's new in C# 15 (official feature list — no span-pattern change)](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15)
- [Microsoft Learn: The history of C# (version-by-version feature lists)](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-version-history)
- [.NET Blog: C# 11 Preview Updates — UTF-8 String Literals and Pattern matching with spans](https://devblogs.microsoft.com/dotnet/csharp-11-preview-updates/)
- [dotnet/csharplang #1881 — pattern matching on Span&lt;char> / ReadOnlySpan&lt;char>](https://github.com/dotnet/csharplang/issues/1881)
- [UTF-8 string literals proposal (dotnet/csharplang)](https://github.com/dotnet/csharplang/blob/main/proposals/utf8-string-literals.md)
- [dotnet/csharplang discussion #6036 — Pattern matching with UTF-8 String Literals (open request)](https://github.com/dotnet/csharplang/discussions/6036)
- Original (partially inaccurate) source: [DEV.to: Pattern Matching on Spans and UTF-8 Literals in C# 15 / .NET 11](https://dev.to/maayurdahake/pattern-matching-on-spans-and-utf-8-literals-in-c-15-net-11-l14)
