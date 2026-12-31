---
title: 'TinyASR: License Transition, On-Device Deployment, and Beam-Search Fallback'
diataxis: Explanation
domain: ai-infrastructure
topic: speech-recognition
source: TheNewStack
source_url: https://thenewstack.io/telegram-tinyasr-apache-license/
date: '2026-12-31'
keywords:
- knowledge-base
- speech-recognition
- ai-infrastructure
- explanations
---
# TinyASR: License Transition, On-Device Deployment, and Beam-Search Fallback

TheNewStack reports that Telegram relicensed the TinyASR speech-recognition library and model weights from GPL-3.0 to Apache 2.0. The linked commit `ded454f` does change `Cargo.toml` from `license = "GPL-3.0-or-later"` and `license-file = "LICENSE"` to `license = "Apache-2.0"`. The preceding commit `8bdecc4` instead added a GPL section 7 permission for app-store distribution while retaining GPL obligations.

**License status needs verification.** The GitHub repository and Hugging Face model pages retrieved on 2026-12-31 still displayed GPL-3.0 / `gpl-3.0`, despite the Apache commit. Do not assume that commercial or closed-source use is permitted from the news article alone: inspect the current `LICENSE`, `Cargo.toml`, Hugging Face metadata, and the exact release or commit being distributed.

![TinyASR license and deployment flow](tinyasr-deployment-license.svg)

## Technical architecture

TinyASR is a multi-threaded Rust library with a C API and WebAssembly support. Its quantized INT4 models are approximately 30–38 MiB per download and about 40–46 MB in memory, covering 75 languages and script variants. The runtime supports streaming transcription plus a higher-accuracy full-context second pass. Hugging Face also provides float32 checkpoints and training, fine-tuning, and quantization scripts.

The official quick start builds the native C library with:

```bash
git clone https://github.com/dkaraush/tinyasr.git
cd tinyasr
cargo build --release --features c-api
```

The resulting library is `target/release/libtinyasr.a`; headers are in `include/tinyasr.h` and `include/tinylid.h`.

## Release and training-data caveats

The article reports that the published crates.io `0.1.0` package still uses GPL-3.0 and an older API, so a registry download should not be assumed to carry the Apache-2.0 license or the current API. It also says the 38 INT4-quantized model packs were trained primarily on the YODAS v3 collection; the browser demo provides a local transcription path, and floating-point checkpoints plus training, fine-tuning, and quantization scripts are available for derivative models.

## Beam-search fallback

PR #92 proposes a guard for long stretches of fast speech: when the beam search's best hypothesis contains fewer than half as many tokens as the greedy transcript, retain the greedy result. The report says this recovered 39 words from an empty beam transcript, compared with 40 greedy words. It also reports `cargo test --release` passing and unchanged word error rate on 15 FLEURS clips for each of English, Spanish, Arabic, Persian, Urdu, Turkish, French, and German. This is a fallback guard, not a change to the beam-search algorithm itself.

## Related KB coverage

- [On-device speech-to-text example](../../../examples/aimachinelearning/multimodal/example-whistle-on-device-speech-to-text.md)

## References

- [Original article: A developer offered Telegram a cut of his revenue to use its AI](https://thenewstack.io/telegram-tinyasr-apache-license/)
- [License update commit `ded454f`](https://github.com/dkaraush/tinyasr/commit/ded454fb883c967cbb970a866170ada4b7f85fc9)
- [Previous app-store license exception `8bdecc4`](https://github.com/dkaraush/tinyasr/commit/8bdecc4d2bdd3eb53f3c7961372f8b102ea86dd0)
- [Beam-search fallback PR #92](https://github.com/dkaraush/tinyasr/pull/92)
- [Official TinyASR Hugging Face repository](https://huggingface.co/TelegramMessenger/TinyASR)
- [Current TinyASR GitHub repository](https://github.com/dkaraush/tinyasr)
- [Crates.io release concern, issue #106](https://github.com/dkaraush/tinyasr/issues/106)
- [YODAS v3 training dataset](https://huggingface.co/datasets/espnet/yodas3)
