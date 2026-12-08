---
title: 'Cohere Transcribe 2: Benchmark Anatomy of the Top Open-Weight ASR Model (and
  its 450M Nano)'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Models
source: HackerNews
source_url: https://cohere.com/blog/transcribe-2
date: 2026-12-08
keywords:
- knowledge-base
- LLM-Models
- AI-LLM
- explanations
---
# Cohere Transcribe 2: Benchmark Anatomy of the Top Open-Weight ASR Model (and its 450M Nano)

On 2026-12-07 Cohere released **Transcribe 2** and **Transcribe 2 Nano (450M parameters)** under **Apache 2.0** — currently the highest-ranked open-weight model on the Hugging Face Open ASR Leaderboard (English and multilingual tracks). Beyond the leaderboard headline, the release is worth understanding as a *benchmark literacy* exercise: it reports WER across six distinct difficulty axes, and the small Nano model's position in that table tells you more about the current ASR landscape than any single score.

## Headline numbers (WER %, lower is better)

| Axis | Transcribe 2 | Context |
| --- | --- | --- |
| Open ASR Leaderboard EN (7-dataset avg) | **4.39** | −1.87 pp vs Cohere Transcribe (03-2026); −3.45 pp vs Whisper large-v3 (7.84 avg per their table) |
| Multilingual (6 European languages) | **2.55** | edges out Microsoft MAI-Transcribe-2 |
| FLEURS (14 languages avg) | **2.99** | >40% lower than Whisper large-v3 and NVIDIA Nemotron 3.5; within 0.3 pp of MAI-Transcribe-2 / ElevenLabs Scribe v3 |
| Arabic (Open Universal Arabic LB) | **19.96** (Nano 22.29) | both beat the dedicated Cohere Transcribe Arabic model |
| CHiME-6 (far-field, multi-speaker) | **13.26** | 38% lower than Scribe v3, 35% lower than Whisper large-v3 |
| Long-form EN (6 datasets) | **7.77** (Nano 8.20) | 9%/4% fewer errors than Nemotron 3.5 |
| Far-Field ASR Leaderboard | **#1** | +2.21 pp lead over 13.3B-parameter Ishiki-ASR-1.0 |
| Code-switching (SwitchLingua) | best open-weight | 64% fewer errors than Nemotron 3.5; trails only MAI-Transcribe-2 on CS-FLEURS |

**Transcribe 2 Nano (450M)** is the interesting data point: it beats NVIDIA Parakeet TDT 0.6B v3 and Alibaba Qwen3-ASR-0.6B on **all six** evaluated benchmarks, and on English (5.22% WER) it beats two commercial APIs — ElevenLabs Scribe v3 and Mistral Voxtral Mini Transcribe 3. Human pairwise evaluations preferred Transcribe 2 over every open-weight competitor and over several proprietary models (Voxtral Mini Transcribe 3, Gemini 3.5 Transcribe).

## What's new as first-class features

Previously bolted on via forced alignment or post-processing, now native in the model:

- **Word-level timestamps** with best-in-class reported accuracy (relevant for captioning/editing pipelines).
- **Automatic language detection** (`language=auto`) — no pre-classifier needed.
- **Verbatim vs clean transcripts** — "clean mode" strips disfluencies; dictation apps (Spokenly, Superwhisper, TypeWhisper, Whisper Memos) adopted it as default.

## Deployment surface

- **Weights**: Hugging Face [`CohereLabs/cohere-transcribe-2.0`](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) + interactive Space; Transformers quickstart; day-one ecosystem compatibility.
- **Serving**: claimed SOTA serving throughput on **vLLM**, new Pareto frontier for offline batch processing — relevant if you're comparing against Parakeet/Nemotron for bulk transcription cost.
- **Managed**: Cohere API and Model Vault.

```bash
curl https://api.cohere.com/v2/audio/transcriptions \
  -H "Authorization: Bearer $CO_API_KEY" \
  -F model=cohere-transcribe-2.0 \
  -F language=auto \
  -F response_format=verbose_json \
  -F 'timestamp_granularities[]=word' \
  -F file=@your-audio.wav
```

## How to read these numbers skeptically

1. **Vendor-selected baselines.** The tables omit some strong open contenders on specific axes (e.g., Ishiki-ASR-1.0 appears only on far-field, where Transcribe 2 leads). Cross-check against the live Open ASR Leaderboard rather than the blog's snapshot.
2. **Benchmark ≠ your domain.** The FLEURS 2.99% is read-speech multilingual; your contact-center audio with accents and code-switching will look closer to their EdAcc/Monsoon numbers (10-18% region).
3. **The Nano result is the deployable insight**: sub-1B open-weight models are now ahead of both last-gen 0.6B rivals *and* several commercial APIs on clean English — edge/offline dictation no longer requires an API contract.
4. A [technical report](http://cohere.com/research/papers/cohere-transcribe-2-0-robust-speech-recognition-with-timestamps-2026-12-07) with methodology is available; evaluation details (decoding settings, VAD preprocessing) matter for reproducing the WER figures.

## References

- [Cohere blog — Introducing Transcribe 2](https://cohere.com/blog/transcribe-2)
- [Weights on Hugging Face](https://huggingface.co/CohereLabs/cohere-transcribe-2.0)
- [Open ASR Leaderboard](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard)
- [Technical report (PDF)](http://cohere.com/research/papers/cohere-transcribe-2-0-robust-speech-recognition-with-timestamps-2026-12-07)
- Related in KB: [GLM-5.2 open-weight model dynamics](explanation-glm-5-2-open-weight-models-self-hosting.md), [Open-weight model lag progress index](explanation-open-weight-model-lag-progress-index-dec2026.md)
