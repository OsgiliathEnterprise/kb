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

## Related KB notes

- `explanation-go-gc-swap-stw-pause.md` — other Go runtime/linker-level production surprises
- `../../developer-tools-practices/ci-performance/` — build-time impact of 2 GB builds

## References

- [The Anthropic and OpenAI SDKs blew up my Go binary size by 75 MB — Joe's Blog](https://jo3-l.dev/posts/chonky-sdk/) (primary source, incl. HN discussion link)
- [reflect.Value.MethodByName docs (DCE caveat)](https://pkg.go.dev/reflect#Value.MethodByName)
- [anthropic-sdk-go issue #487: 2 GB build requirement](https://github.com/anthropics/anthropic-sdk-go/issues/487)
- [openai-go audiovoice.go union example](https://github.com/openai/openai-go/blob/main/audiovoice.go)
