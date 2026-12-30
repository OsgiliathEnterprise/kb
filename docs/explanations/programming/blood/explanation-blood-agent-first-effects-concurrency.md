---
title: 'Blood: Typed Effects and Structured Concurrency for Agent-Written Code'
diataxis: Explanation
domain: programming
topic: blood
source: DEV.to Tech News
source_url: https://dev.to/frpboy/what-is-blood-the-agent-first-language-from-the-opencode-team-5fh0
date: '2026-12-30'
keywords:
- knowledge-base
- blood
- programming
- explanations
---
## What the article adds

The DEV.to article presents Blood as an agent-first language whose main design goal is to make side effects, failures, and concurrency explicit. The official Blood site and repository confirm a broader set of features: compile-time ownership, typed resource requirements, fakes for tests, scoped tasks, and native/WebAssembly compilation.

This is not just a syntax for AI agents. The useful pattern for agent-written code is to expose hidden capabilities in the function interface so that tests and review can address them directly.

## Typed effects and fakes

Blood function signatures can declare required services and possible failures:

```blood
fn page_size() -> u64
needs { std.sys.Fs }
```

The `needs { ... }` requirement makes a resource dependency visible instead of hiding it inside an implementation. The `fails { ... }` construct similarly exposes failure capabilities, while `provide` supplies concrete implementations or test fakes. The article's HTTP example uses `needs { http.Client }` and describes `MockHttp` as a way to keep tests away from the network.

For agent-generated code, this is a useful review checkpoint: a function that appears local but declares network, filesystem, or process capabilities needs special scrutiny.

## Structured concurrency

Blood also provides scoped tasks, parallel mapping, timeouts, cancellation, `race`, and `race_ok`. The repository's deterministic concurrency example uses `race` with two sleeping replicas and expects the shorter sleep to win:

```blood
let response = race faster slower;
```

The official site distinguishes `race` from `race_ok`; callers should check which completion semantics they need rather than treating them as interchangeable.

![Blood typed-effects and concurrency flow](blood-effects-concurrency.svg)

## Agent workflow and installation

The repository describes this agent loop:

1. Edit or generate Blood code.
2. Run `blood test`.
3. Run `blood check`.
4. Run `blood lint`.

The documented global installation is:

```bash
npm install -g blood
```

These commands were found in the official README, but Blood was not built or executed in this research run.

## Limits

Blood is early pre-alpha. The project says to expect breakage before version 1.0, the ownership checker still has gaps, and cryptography/TLS must not be used in production. The site now recommends its AWS-LC wrappers for real applications, while also noting that those wrappers are new; this does not make production use safe.

See the related [Blood Web/WASM note](explanation-blood-web-wasm-framework.md) for the existing WebAssembly coverage.

## References

- [What is Blood? The agent-first language from the OpenCode team — DEV.to](https://dev.to/frpboy/what-is-blood-the-agent-first-language-from-the-opencode-team-5fh0)
- [Blood official documentation — effects and concurrency](https://blood-lang.org/)
- [Blood repository and README — anomalyco/blood](https://github.com/anomalyco/blood)
