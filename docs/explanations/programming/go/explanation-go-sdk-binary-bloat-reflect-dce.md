---
title: 'Why Anthropic/OpenAI Go SDKs Add 75 MB to Your Binary: reflect.MethodByName
  Kills DCE'
diataxis: Explanation
domain: programming
topic: go
source: HackerNews
source_url: https://jo3-l.dev/posts/chonky-sdk/
date: 2026-12-16
keywords:
- knowledge-base
- go
- programming
- explanations
---
# Why Anthropic/OpenAI Go SDKs Add 75 MB to Your Binary: reflect.MethodByName Kills DCE

Joseph Liu found a small Go project that makes basic LLM API calls compiling to a **100+ MB binary, ~75 MB of it from the Anthropic + OpenAI Go SDKs** — despite calling exactly one endpoint. Two independent causes compound: a known Go linker limitation and SDK design choices.

## Cause 1: runtime reflection globally disables DCE for exported methods

Go's dead-code elimination is inhibited by **runtime reflection**: `reflect.Value.MethodByName` can query *any* method by name on a runtime value, so the linker must keep methods it cannot prove unreachable. The critical, documented behavior (see the `reflect` pkg docs): **when the argument to `MethodByName` is not statically known, the linker conservatively disables DCE for all exported methods globally** — even in packages unrelated to the reflection user.

The author's project never imported `reflect` directly — but it used `html/template` for a static website component, and `html/template` uses runtime reflection heavily (templates access arbitrary fields/methods on context values). Because `openai.Client` / `anthropic.Client` values exist elsewhere in the codebase and service types are reachable from those Client types, the linker linked in **~500 OpenAI/Anthropic service methods (~300k lines) while one was actually called**.

Measured isolation — temporarily removing `html/template`:

| SDK | With html/template | Without |
|---|---|---|
| Anthropic | 25 MB | 8 MB |
| OpenAI | 51 MB | 25 MB |

## Cause 2: init()-registered union discriminators keep types alive

The residual bloat is the SDKs' own fault. Generated union response types (one of several variants selected by a discriminator tag) register their variants **at package init time**:

```go
type AudioVoiceNewParams struct {
    OfAudioSample *AudioVoiceNewParamsBodyAudioSample `json:",inline"`
    OfPrompt      *AudioVoiceNewParamsBodyPrompt      `json:",inline"`
    paramUnion
}

func init() {
    apijson.RegisterUnion[AudioVoiceNewParams]("type",
        apijson.Discriminator[AudioVoiceNewParamsBodyAudioSample]("audio_sample"),
        apijson.Discriminator[AudioVoiceNewParamsBodyPrompt]("prompt"),
    )
}
```

`func init` always runs at package initialization, so every variant type is referenced at runtime **even if your code never mentions the type** — DCE can never remove them. The author notes pointing an LLM at this exact issue produced a reasonable fix proposal nearly immediately; the responsibility argument: regardless of linker/codegen root causes, SDK publishers have a duty of care to work around well-known toolchain limitations (comparable auto-generated SDKs like AWS's do not pull in nearly as much for basic use). The Anthropic SDK separately requires **2 GB just to build** (upstream issue #487).

## Practical takeaways for Go + LLM APIs

- **Diagnose before blaming**: check what the linker keeps (`-ldflags="-v"` symbol dump, or `go tool nm` size sort); attribute per-package growth by building with suspect imports stubbed.
- **`html/template` (and anything using reflective `MethodByName`) in the same binary as big SDKs is a size multiplier**, not additive.
- For basic LLM calls, **plain `net/http` against the REST API** is the robust fix — the author replaced both SDKs with direct HTTP calls and the build became snappy again (top HN suggestion on the post).
- If you must use SDKs, isolate them in a separate binary/service so the template-heavy front-end binary doesn't pay the reflection tax.

## HN follow-up (2026-12-15): vendor responses, workarounds, independent reproduction

**Vendor fixes shipped in-thread.** An OpenAI engineer cut **20% off openai-go binary size immediately** after the post ([commit bcf0945](https://github.com/openai/openai-go/commit/bcf09451608efc003)), followed by another **10%** ([PR #1411](https://github.com/openai/openai-go/pull/1411)), and said an **endpoint-only "Responses API" package** is under discussion. An Anthropic engineer published a workaround: **store only the service you call, not the whole client** —

```go
- type server struct{ client anthropic.Client }
+ type server struct{ messages anthropic.MessageService }
- &server{client: anthropic.NewClient()}
+ &server{messages: anthropic.NewClient().Messages}
```

Holding the full `Client` keeps every service type reachable, so with `html/template` linked in nothing can be pruned; in their test server this took the binary **48.1 MB → 30.2 MB** (→ 20.4 MB with `-ldflags="-s -w"` debug-symbol strip).

**Reflection killers are more numerous than `html/template` alone.** A Go desktop-app maintainer (Juggler) hit the same wall and found **four** things disabling method pruning: `html/template`, gRPC's `x/net/trace` (dragged in by Google's genai SDK), a GUI framework's reflection-based method binding, and — worst — **genai shipping its test record/replay client in non-`_test.go` files**, whose package-level `go-cmp` comparers call `reflect.Type.Method`, retaining most of the OpenAI/Anthropic SDKs' unused methods just from importing genai. Fixing all four took their binary **>120 MB → 80 MB**.

**Independent reproduction** (Go 1.26, `anthropic-sdk-go` v1.84.0, `openai-go/v4` v4.8.0): plain-HTTP call 8.8 MB; both SDKs 52 MB; both SDKs **+ `html/template` 60.7 MB; and storing the client structs behind an interface (`map[string]any`) with a template present → 97.2 MB** (67.9 MB with `-s -w`). Key refinement: the multiplier fires when client types become **linker-reachable via an interface value** (dependency containers, context values, logger calls) — the template alone only adds ~7–9 MB. SDKs cost ~43 MB over plain HTTP *before* any reflection (OpenAI ≈ 32 MB is the bulk; module sizes: ~243k lines OpenAI, ~148k lines Anthropic; ~174 + ~101 `apijson.RegisterUnion` init calls counted).

**CI-detectable symptom** — count pruned-proof exported `*Service` methods that made it into the binary:

```sh
go tool nm ./your-binary | grep -cE ' T .*\(\*[A-Za-z]*Service\)\.[A-Z][A-Za-z]*$'
```

The reproducer's builds printed **2** (healthy, matches code) vs **924** (pruning disabled). If the count is in the hundreds, something in your program switched method pruning off.

## Related KB notes

- `explanation-go-gc-swap-stw-pause.md` — other Go runtime/linker-level production surprises
- `../../developer-tools-practices/ci-performance/` — build-time impact of 2 GB builds

## References

- [The Anthropic and OpenAI SDKs blew up my Go binary size by 75 MB — Joe's Blog](https://jo3-l.dev/posts/chonky-sdk/) (primary source, incl. HN discussion link)
- [reflect.Value.MethodByName docs (DCE caveat)](https://pkg.go.dev/reflect#Value.MethodByName)
- [anthropic-sdk-go issue #487: 2 GB build requirement](https://github.com/anthropics/anthropic-sdk-go/issues/487)
- [openai-go audiovoice.go union example](https://github.com/openai/openai-go/blob/main/audiovoice.go)
- [HN discussion with OpenAI/Anthropic engineer replies](https://news.ycombinator.com/item?id=50906767)
- [Independent reproduction: ten builds, interface-reachability refinement](https://rubankarthick.com/blog/a-go-developer-says-the-anthropic-and-openai-sdks-added-75-mb-to-his-binary-what)
