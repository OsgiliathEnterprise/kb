---
title: ArkType 3.0 — Precompiled Set-Theoretic TypeScript Validators, and the Zod
  Migration Path
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: HackerNews
source_url: https://arktype.io/docs/blog/3.0
date: 2026-12-04
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# ArkType 3.0 — Precompiled Set-Theoretic TypeScript Validators, and the Zod Migration Path

**ArkType 3.0 reached general availability** (announced via Show HN, Dec 2026). The headline: ArkType now **precompiles**. A build plugin (`@ark/aot`) turns each `Type` into a standalone validator at build time — definitions don't change, but you stop paying for them in speed, startup, or size. This removes the last objection that used to push teams toward Typia (fast but required a build step) or Valibot (small).

## The trade-off it collapses

Runtime validators have historically forced a pick of two: ArkType for speed, Valibot for size, Typia if you can live with a build step. With precompilation, 3.0 claims to be **the smallest and fastest TypeScript validator, quickest to start too**:

- Precompiled ArkType beat **Zod 4 in all 32 benchmark scenarios**, by a median of **15×**.
- It also beat Zod 4's `z.compile` in 32 of 32, by a median of **5.3×**.

Definitions still read like the types you'd write anyway, are checked by `tsc` as you type, and infer their output type:

```ts
const User = type({
    name: "string > 0",
    email: "string.email",
    "age?": "number.integer >= 0"
})
type User = typeof User.infer
// { name: string; email: string; age?: number }
```

Precompiling doesn't change the definitions or the inferred types.

## Switching from Zod: one command and one prompt

The migration is designed to be agent-driven:

```shell
npx skills add arktypeio/arktype
```

Then ask your coding agent "Migrate this project from Zod to ArkType." The skill converts each schema in place, checks its work with the project's typecheck and tests, and — before removing `zod` — runs each schema not covered by tests against its Zod original on the same inputs. Where a dependency accepts only Zod (e.g., MCP SDK v1), it keeps Zod for that call. Adding "and precompile it" does both in one pass.

Schema translation preserves names and messages:

```ts
// Before (Zod)
const Signup = z.object({
    email: z.email("Enter a valid email"),
    password: z.string().min(8, "Use 8 or more characters"),
    role: z.enum(["admin", "member"])
})

// After (ArkType)
const Signup = type({
    email: type("string.email").message("Enter a valid email"),
    password: type.string.atLeastLength(8, "Use 8 or more characters"),
    role: "'admin' | 'member'"
})
```

Error semantics mirror Zod: `issue.message` shows exactly the message you wrote (no path), while `.summary` prefixes paths for logs; a missing key also reports its value's message (Zod's `required_error` behavior); `.refine()` messages become `ctx.reject({ message, relativePath })` in `.narrow()`. The skill sets `onUndeclaredKey: "delete"` once so objects keep stripping undeclared keys the way `z.object()` does.

## Interop: Standard Schema everywhere

Every `Type` is a **Standard Schema** that writes its own JSON Schema, so existing integrations take it in the same call: tRPC, TanStack Form, `@t3-oss/env`; react-hook-form via `standardSchemaResolver`; AI SDK v6 and MCP SDK v2 as a tool's `inputSchema`.

Migration can be incremental: **a Zod schema works inside an ArkType definition**, so you can convert file by file and leave shared schemas for last.

## Set theory at build time, JSON Schema both ways

- `.extends()`, `.equals()`, `.overlaps()` relate Types to each other — and to plain JSON Schemas read back via `fromJsonSchema` (Standard or plain).
- `.and()`, `.or()`, `.toJsonSchema()` combine and convert; `toJsonSchema` emits **draft 2020-12, draft-07, OpenAPI 3.0, or OpenAPI 3.1**. A precompiled validator keeps the JSON Schema where the build sees code read it, so MCP SDK, AI SDK, and OpenAPI generators get it with nothing to configure.
- Errors are data: an `ArkErrors`' `issues` are plain objects discriminated by `code`. ArkType's own English messages don't print the offending value, keeping data out of logs.

## Other 3.0 changes

- **Editors:** JetBrains IDEs, Neovim and Helix join VS Code; a Zed extension awaits marketplace review (all tested against the VS Code extension's fixtures).
- **Docs for agents:** every docs page is also Markdown (e.g., `/docs/blog/3.0.md`), with an `llms.txt` index; code samples show inferred types; the playground runs the real parser in the browser.
- **Breaking changes** are listed per-change with replacements in the upgrading guide and package CHANGELOGs (`arktype`, `@ark/aot`, `@ark/fast-check`, `arkregex`, `@ark/attest`).

## When this matters

If a TypeScript service validates large volumes of payloads (API boundaries, MCP tool inputs, OpenAPI generation), 3.0's precompiled path removes the runtime cost while keeping type inference and Zod-compatible DX — and the agent-driven migration lowers the switching cost enough that "we're on Zod" is no longer a durable reason to stay.

## References

- [Announcing ArkType 3.0 (ArkType blog)](https://arktype.io/docs/blog/3.0)
- [arktypeio/arktype (GitHub)](https://github.com/arktypeio/arktype)
- [Standard Schema](https://arktype.io/docs/standard-schema)
