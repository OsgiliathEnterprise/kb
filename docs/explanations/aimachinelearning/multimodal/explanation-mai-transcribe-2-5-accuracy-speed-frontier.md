---
title: 'MAI Transcribe 2.5: The Accuracy-vs-Speed Frontier in Production ASR'
diataxis: Explanation
domain: ai-machine-learning
topic: multimodal
source: HackerNews
source_url: https://microsoft.ai/news/mai-transcribe-2-5/
date: 2026-12-06
keywords:
- knowledge-base
- multimodal
- ai-machine-learning
- explanations
---
# MAI Transcribe 2.5: The Accuracy-vs-Speed Frontier in Production ASR

Microsoft's **MAI Transcribe 2.5** (released December 2026) is interesting less as a product
announcement than as a **data point on the ASR accuracy/speed Pareto frontier**: it is currently
the only model in Artificial Analysis' "attractive quadrant" (speed factor > 250 **and** AA-WER
Index &lt; 2.25%). For anyone choosing a transcription backend, the release is a useful template for
how to *read* ASR benchmarks — and where vendor numbers and independent numbers disagree.

![MAI Transcribe 2.5 on the AA-WER index vs speed factor frontier](mai-transcribe-2-5-accuracy-speed.svg)

## Headline specs (vendor-reported)

| Property | Value |
|---|---|
| Price | **$0.10 per hour of audio** |
| Throughput | **1 hour of audio in under 6 seconds** (non-streaming) |
| Languages | **65**, with automatic language detection |
| Keyword biasing | **up to 10,000 terms** per request (~10× competitors) |
| WER vs MAI Transcribe 2 | **−23% relative** across the previously supported 60 languages |
| Speaker diarization | **−66% Word Diarization Error Rate (WDER)** in complex meetings |

Keyword biasing at 10k terms changes the integration pattern: instead of fine-tuning or
post-correction pipelines, an entire product catalog, drug formulary, or CRM contact list fits in
one request's bias list — the argument for it is rare-but-critical terms (drug names, SKUs,
tickers, street names) that acoustic models systematically mishear.

## Benchmark reading: three different rulers

1. **Artificial Analysis AA-WER Index vs Speed Factor** (third-party, non-streaming, Dec 2026).
   The frontier positions (speed factor, AA-WER index):
   - MAI Transcribe 2.5: **425.7, 1.95%** — fastest and tied-most-accurate
   - Scribe v3: 56.2, 1.95% (same accuracy, ~7.6× slower)
   - MAI Transcribe 2: 351.7, 2.04%
   - Zoom Scribe V2.1 Pro: 191.2, 2.06%
   - Gemini 3.5 Transcribe: 113.2, 2.60%
   - Rumble-2: 307.3, 2.68%
   Only MAI Transcribe 2.5 clears both quadrant thresholds (SF > 250, AA-WER &lt; 2.25%).
2. **FLEURS test split, 64 languages, mean per-example WER**: MAI Transcribe 2.5 **4.5%** vs
   Scribe v3 **5.2%**, Gemini 3.5 Transcribe **6.5%**, GPT-Transcribe **12.4%**. Caveats baked
   into the table: Serbian excluded (script divergence), Whisper large-v3 scored 0% on unsupported
   Odia — averaging across language subsets is highly sensitive to which languages are included.
3. **David AI leaderboard (21 languages, unscripted native-speaker conversation)**: ranked
   **#1** — this is the closest proxy to real call-center/podcast traffic, and the vendor leading
   an independent messy-speech leaderboard is a stronger signal than clean read-speech WER.

**How to use these numbers**: AA-WER is an aggregate over curated sets; per-language WER spreads
massively (e.g. the David AI table shows per-language WER from ~3% to >40% across the same
vendors). For a production decision, benchmark on *your* language mix and noise profile; treat the
frontier plot as a coarse filter, and diarization (cpWER/WDER) as a separate axis — most teams
that adopt ASR for meeting summaries fail on speaker attribution, not transcription.

## Architecture disclosure level

The post is a product release: **no architecture, parameter count, training-data, or RTF-method
details** are published ("MAI models are built by Microsoft AI" only). Treat all vendor numbers
accordingly; the AA-WER and David AI rankings are the checkable claims.

## Decision rules

- Choosing an ASR API today: the accuracy-vs-speed frontier is real — Scribe v3 matches 2.5's
  accuracy at 1/8 the speed; pick based on whether you are throughput- or accuracy-bound.
- 10k-keyword biasing removes the usual justification for custom ASR fine-tuning on domain
  vocabularies — test bias lists before committing to a fine-tune.
- If downstream tasks attribute text to speakers, evaluate **WDER/cpWER explicitly**; they move
  independently of WER.

## Related notes

- [Whistle On-Device Speech-to-Text](../../../examples/aimachinelearning/multimodal/example-whistle-on-device-speech-to-text.md) — the open-source alternative on this frontier
- [Claude Unified Memory Architecture](../agentarchitecture/explanation-claude-unified-memory-architecture.md)

## References

- [MAI Transcribe 2.5: The new frontier of speech recognition (Microsoft AI)](https://microsoft.ai/news/mai-transcribe-2-5/)
- [MAI Transcribe 2.5 model page (Microsoft AI)](https://microsoft.ai/models/mai-transcribe-2-5/) — canonical spec/use-case page (meeting transcription, contact-center diarization, keyword biasing)
- [Artificial Analysis — Speech to Text (non-streaming), AA-WER Index vs Speed Factor, December 2026](https://artificialanalysis.ai/speech-to-text/non-streaming) — third-party benchmark source
- [David AI multilingual ASR leaderboard (21 languages)](https://research.withdavid.ai/blog/dai-asr-i18n)
