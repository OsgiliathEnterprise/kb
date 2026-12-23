---
title: How Browser TTS Became 12.9× Faster with Distillation and a Custom WebAssembly
  Runtime
diataxis: Explanation
domain: AI-LLM
topic: Voice-Assistants
source: HackerNews
source_url: https://mesmer.tools/free-tools/tts-generator
date: 2026-12-22
keywords:
- knowledge-base
- Voice-Assistants
- AI-LLM
- explanations
---
# How Browser TTS Became 12.9× Faster with Distillation and a Custom WebAssembly Runtime

The [Paradee browser TTS page](https://mesmer.tools/free-tools/tts-generator) demonstrates a complete local speech pipeline: text is converted to phonemes by a JavaScript port of **misaki**, a distilled voice model runs in the **pdn WebAssembly engine**, and audio is streamed from a background worker. The page reports a **12.9× speed-up** over its Paradee v1.1 baseline on one desktop CPU core. The benchmark used a single thread of an Intel Core i7-14700K; quality checks covered 400 development sentences across three seeds, 1,600 additional held-out sentences, and a second speech recognizer. Those are the author's measurements, not an independent benchmark.

The current demo also offers nine additional voices distilled from **Phonon-31m-en**, separate from the original Heart/Paradee path. Single-voice files are 2.3–6.9 MB; the page says the comparison's first run downloads about 22 MB.

![Browser TTS pipeline](browser-tts-pdn-pipeline.svg)

## Where the time and memory go

The baseline Paradee v1.1 model is described as 7.6M parameters, an 8.46 MB file, about **15× real-time** on the test core, and a 3.6-second cold start to first sound. The final pdn configuration is much smaller and streams audio: the page reports a 136 kB runtime instead of onnxruntime-web's 21.6 MB runtime, a 2.32 MB model for the smallest configuration, and roughly 60 ms to first sound in the reported local test.

The optimization sequence combines several independent techniques:

1. **Faster DSP**: closed-form sine banks, block STFTs, and session-built tables.
2. **Smaller text model and packed weights**: 4/6/8-bit storage with unpacking at load.
3. **Copy-free decoder head**: tensor layouts designed to avoid inter-stage copies.
4. **Decoder-head redesign**: a GAN-trained head and a distilled, narrower trunk.
5. **Quantization-aware training**: int8 math for the largest matrix multiplications.
6. **Streaming architecture**: removal of the LSTM path and chunked text/decoder processing.
7. **Custom pdn runtime**: SIMD128/relaxed-SIMD, int8 dot products, FFT-based DSP, and streaming.

The important system lesson is that model distillation alone is not enough: runtime size, memory traffic, and time-to-first-audio determine the interactive experience.

## Quality, portability, and licensing checks

The page reports UTMOS and word-error-rate results within noise of the baseline, with some statistically significant naturalness gains for the full v2f model. Phone numbers are explicitly **emulated** with Chrome CPU throttling, so treat absolute phone timings as estimates rather than device lab results.

Before reusing the bundle, verify the published hashes:

```bash
sha256sum -c SHA256SUMS
```

Check the license notices carefully. The models, engine, and JavaScript are identified as Apache-2.0, but the optional **eSpeak NG** phonemizer fallback is GPL-3.0-or-later. eSpeak NG is **not bundled**: the misaki lexicon covers 96.5% of words in the author's test set, and eSpeak NG is loaded from jsDelivr only for uncovered words. Review that network dependency in offline or tightly controlled deployments. Preserve the required Kokoro, Paradee, Phonon, and voice-dataset credits, including the separate Phonon-31m-en student voices.

## References

- [Original TTS article and interactive demo](https://mesmer.tools/free-tools/tts-generator)
- [Published model checksums](https://mesmer.tools/paradee/onnx/SHA256SUMS)
- [pdn bundle checksums](https://mesmer.tools/paradee/v2/SHA256SUMS)
- [Kokoro-82M inference library](https://github.com/hexgrad/kokoro) — Apache-2.0 license.
- [Kokoro-82M model card](https://huggingface.co/hexgrad/Kokoro-82M) — original model credits.
- [Paradee-8M v1.1](https://huggingface.co/sahilmahendrakar/Paradee-8M-v1.1) — baseline model and credits.
- [Phonon-31m-en](https://huggingface.co/gradium/phonon-31m-en) — source model for the nine additional voices.
