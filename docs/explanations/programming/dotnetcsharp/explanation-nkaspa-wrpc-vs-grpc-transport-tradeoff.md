---
title: Why NKaspa Speaks wRPC Instead of Hand-Rolled gRPC in C#/.NET
diataxis: Explanation
domain: programming
topic: dotnet-csharp
source: DEV.to Tech News
source_url: https://dev.to/lifeme2027/why-nkaspa-uses-wrpc-instead-of-hand-rolled-grpc-in-cnet-alpha-3kph
date: 2026-11-30
keywords:
- knowledge-base
- dotnet-csharp
- programming
- explanations
---
# Why NKaspa Speaks wRPC Instead of Hand-Rolled gRPC in C#/.NET

Kaspa's official SDKs cover Rust, WASM, and Python — no C#. The usual .NET fallback is to pull `rusty-kaspa`'s `.proto` definitions and generate a gRPC client yourself. **NKaspa** (MIT-licensed community library, `0.1.11-alpha` on NuGet, *not* an official SDK, not security-audited) takes the opposite route: it speaks **Kaspa wRPC** — JSON or Borsh over WebSocket — and includes no gRPC client at all. Passing a Kaspa gRPC port (`16110`, `16210`, `16510`, `16610`) to `KaspaRpcClient.Create` immediately throws `ArgumentException`.

This is a good case study in transport-choice trade-offs for .NET clients of Rust-backed daemons.

## 1. Zero gRPC/Protobuf toolchain overhead

A hand-rolled Kaspa gRPC client drags in `Grpc.Net.Client`, `Google.Protobuf`, and `Grpc.Tools`, plus a **build-time `.proto` sync pipeline** every time `rusty-kaspa` changes its protobuf schemas.

NKaspa targets both `net8.0` and `netstandard2.1` with exactly **two** NuGet dependencies:

- `NBitcoin.Secp256k1` (3.1.6) — secp256k1 / Schnorr / ECDSA cryptography
- `System.Text.Json` (8.0.5) — JSON serialization

Everything in `NKaspa.RPC` runs on .NET's built-in `ClientWebSocket` (`HttpClient` for the resolver). No protobuf code-gen step, no native gRPC transport to bundle across desktop, server, or `netstandard2.1` consumers. For a library that must stay buildable everywhere .NET runs, dropping the whole protobuf toolchain is the dominant cost.

## 2. Public nodes and resolvers speak wRPC over TLS

In the `rusty-kaspa` ecosystem, public community endpoints are commonly behind TLS reverse proxies on port **443**, exposed via wRPC WebSocket paths (`/kaspa/testnet-10/wrpc/json`, `/kaspa/testnet-10/wrpc/borsh`) and discovered through the public wRPC resolver network (`GET /v2/kaspa/{network}/{tls|any}/wrpc/{json|borsh}`).

`KaspaResolver` implements that lookup directly: it queries the 16 public resolver URLs from `rusty-kaspa`'s `Resolvers.toml` in shuffled order (5-second timeout each), falls back to `DefaultFallbackEndpoints` (`wss://eva.kaspa.green` mainnet; `wss://vector-10.kaspa.green`, `wss://muon-10.kaspa.blue` testnet-10) if every resolver fails, or throws `KaspaResolverException` when you pass an empty fallback list to disable fallbacks.

Practical consequence: a .NET app or wallet prototype can connect to a **public testnet-10 node without running a local gRPC node first**, while you can still point directly at your own `ws://`/`wss://` URL when you run `kaspad`.

## 3. JSON and Borsh coexist behind one interface

Both `KaspaWrpcJsonClient` and `KaspaWrpcBorshClient` implement `IKaspaRpcClient` (the same wallet/node operations: `EnsureReadyAsync`, `GetServerInfoAsync`, `GetBlockDagInfoAsync`, `GetSinkBlueScoreAsync`, `GetVirtualChainFromBlockAsync`, `GetUtxosByAddressesAsync`, balance queries, `SubmitTransactionAsync`, `GetFeeEstimateAsync`, `GetBlockAsync`, plus push subscriptions `NotifyUtxosChangedAsync`, `NotifyVirtualDaaScoreChangedAsync`, `NotifyBlockAddedAsync`). Encoding is picked per connection:

| Network | gRPC (rejected) | wRPC Borsh | wRPC JSON |
| --- | --- | --- | --- |
| Mainnet | 16110 | 17110 | 18110 |
| Testnet | 16210 | 17210 | 18210 |
| Simnet | 16510 | 17510 | 18510 |
| Devnet | 16610 | 17610 | 18610 |

`KaspaRpcEncoding.Auto` resolves a URL with deliberately **fail-fast** rules:

1. **gRPC ports always fail fast** — the four gRPC ports throw `ArgumentException` even if you explicitly pass `Json` or `Borsh`.
2. **URL path wins over port** — `/wrpc/borsh` (or any `/borsh`) selects Borsh; `/wrpc/json` (or any `/json`) selects JSON.
3. **No silent guessing on 443** — if both path and port are ambiguous (e.g. `wss://example.com` with no encoding segment), `Create` throws instead of picking one.
4. **Wire-level mismatch fails fast** — a JSON client receiving a binary frame, or a Borsh client receiving a text frame (such as a JSON handshake), immediately fails pending calls with `KaspaRpcEncodingMismatchException` rather than hanging to `RequestTimeout` or looping reconnects.

The design principle: never let a misconfigured connection fail *slowly and ambiguously*.

## Usage sketch (testnet-10, read-only)

```csharp
dotnet add package NKaspa --version 0.1.11-alpha
```

```csharp
var options = new KaspaWebSocketOptions
{
    ConnectTimeout = TimeSpan.FromSeconds(15),
    RequestTimeout = TimeSpan.FromSeconds(30),
    MaxMessageBytes = 16 * 1024 * 1024, // 16 MiB default cap
    AutoReconnect = false               // opt-in; off by default
};

await using var rpc = KaspaRpcClient.Create(
    "wss://vector-10.kaspa.green/kaspa/testnet-10/wrpc/json",
    KaspaRpcEncoding.Auto, options);

await rpc.ConnectAsync();
// Typed KaspaWrpcException subclasses if wrong network, not synced, or no --utxoindex:
await rpc.EnsureReadyAsync(Network.Testnet, requireSynced: true, requireUtxoIndex: true);

var info = await rpc.GetServerInfoAsync();
var dag  = await rpc.GetBlockDagInfoAsync();
```

Or automatic public-node discovery: `new KaspaResolver(transport: KaspaResolverTransport.Tls)` → `await resolver.ConnectAsync(Network.Testnet, KaspaRpcEncoding.Json)`.

## When you should still use gRPC (and alpha limits)

- **gRPC-only infrastructure or admin/mining RPCs** not covered by `IKaspaRpcClient` — generate a client from the official `rusty-kaspa` `.proto` files.
- **Alpha & unaudited**: `0.1.11-alpha` is for experimentation and testnet development, not audited production custody.
- **Unimplemented features**: full block types; BN254 pairing and RISC0 STARK verification (`OP_ZKPRECOMPILE` only checks tag/cost/layout and does not push true) — don't expect ZK covenant verification in NKaspa.
- **Safe reconnect defaults**: `AutoReconnect` defaults to `false`; even when enabled, in-flight requests fail rather than being silently resent, so a `SubmitTransactionAsync` is never blindly replayed by the transport layer (idempotency stays the caller's problem).

## The general lesson

For .NET clients of Rust daemons that expose both gRPC and WebSocket RPCs: if public endpoints already speak wRPC over TLS/443, a WebSocket + JSON/Borsh client can beat hand-rolled gRPC on every axis that matters to a *library* — dependency count, code-gen pipeline, target-framework coverage, and out-of-the-box connectivity to public nodes — at the cost of giving up gRPC-only surfaces until you need them.

## References

- [Why NKaspa Uses wRPC Instead of Hand-Rolled gRPC in C#/.NET (DEV.to)](https://dev.to/lifeme2027/why-nkaspa-uses-wrpc-instead-of-hand-rolled-grpc-in-cnet-alpha-3kph)
- [NKaspa repository (MIT)](https://github.com/lifeme2027/NKaspa)
- [rusty-kaspa: multi-protocol RPC support (gRPC, wRPC-Borsh, wRPC-JSON)](https://github.com/kaspanet/rusty-kaspa)
- [Kaspa integration docs — port selection](https://docs.kaspa.org/integrate/getting-started)
