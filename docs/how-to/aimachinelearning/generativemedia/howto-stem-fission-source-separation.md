---
title: Run Stem Fission music source separation
diataxis: How-to Guide
domain: ai-machine-learning
topic: generative-media
source: 'GitHub: facebookresearch/stem-fission'
source_url: https://github.com/facebookresearch/stem-fission
date: '2026-12-29'
keywords:
- knowledge-base
- generative-media
- ai-machine-learning
- how-to
---
# Run Stem Fission music source separation

Stem Fission is a music source-separation model that splits a song into vocals, drums, bass, and other instruments. The repository provides reference inference code, not a highly optimized serving stack. A GPU is strongly recommended.

## Models and resource requirements

| Model | Input | Outputs | Parameters | Storage | vRAM at bf16 |
| --- | --- | --- | ---: | ---: | ---: |
| `v1-Large` (default) | Song | `vocals`, `drums`, `bass`, `other` | 1034M | 4.1 GB | 7 GB |
| `v1-Small` | Song | `vocals`, `drums`, `bass`, `other` | 444M | 1.8 GB | 4 GB |
| `dereverb-v1-Large` | Isolated vocals | `vocals`, `reverb` | 909M | 3.6 GB | 7 GB |

The repository says `v1-Small` runs around 40× faster than the large model and is intended for consumer or on-device hardware. That is the project's claim, not an independent benchmark in this note.

## Install and run

Python 3.11 or later is required. WAV works out of the box; FLAC and MP3 require the system libraries needed by TorchCodec.

```bash
python3 -m pip install git+https://github.com/facebookresearch/stem-fission
stem-fission song.wav
```

The default command writes `separated/song/vocals.wav`, `drums.wav`, `bass.wav`, and `other.wav` as 32-bit float files with the input's length and sample rate. Weights are downloaded on first use.

Other documented CLI forms are:

```bash
# Only vocals, faster but lower quality
stem-fission one.flac two.mp3 --stems vocals --quality medium

# Small model and a chosen output directory
stem-fission song.wav --model v1-Small --output-dir stems

# Remove reverb from isolated vocals
stem-fission vocals.wav --model dereverb-v1-Large
```

Use `stem-fission --help` for the complete option list.

## Python API

```python
from stem_fission import StemSeparator, load_audio, save_wav

separator = StemSeparator.from_pretrained(
    "v1-Large", stems=["vocals", "other"]
)
waveform, sample_rate = load_audio("song.wav")
stems = separator.separate(waveform, sample_rate)
save_wav("vocals.wav", stems["vocals"], sample_rate)
```

The input waveform is a float tensor shaped `[channels, samples]`, with one or two channels at any sample rate. Each output stem is a stereo tensor shaped `[2, samples]` at the same sample rate.

The `other` output of `v1-Large` and the `reverb` output of `dereverb-v1-Large` are **residuals** after subtracting the other stems, not dedicated models of other instruments or reverb.

## Quality, speed, and weights

Songs are processed in overlapping eight-second chunks. Quality controls overlap and, for `v1-Large`, refinement passes:

| Quality | `v1-Large` passes | Chunks per sample | Relative large-model time | Relative small-model time |
| --- | ---: | ---: | ---: | ---: |
| `medium` | 1 | 2 | 1× | 1× |
| `high` | 3 | 2 | 3× | 1× |
| `highest` | 3 | 4 | 6× | 2× |

`v1-Small` defaults to `medium`; the other models default to `highest`. `v1-Large` runs one network per stem, so requesting only vocals, bass, or drums takes about one third of the time. `v1-Small` separates everything jointly, so that saving does not apply.

Weights are cached by default in `~/.cache/torch/hub/checkpoints`. Select another location with `--weights-dir` or `weights_dir`. To download them ahead of time:

```bash
hf download facebook/stem-fission \
  --include "stem-fission-v1-Small-*.pt" --local-dir weights
stem-fission song.wav --model v1-Small --weights-dir weights
```

## Caveats

- The reference implementation can be accelerated further with tuned kernels, but those kernels are not supplied.
- The README's listening-quality claim is a project report; evaluate your own audio and quality settings before production use.
- Code and weights are released under the MIT license. Audio encoder weights derived from PupuM2D are also covered by its MIT license; retain the applicable license notices.

## References

- [Stem Fission repository and README](https://github.com/facebookresearch/stem-fission)
- [Hugging Face weights](https://huggingface.co/facebook/stem-fission)
- [Paper: Stem Fission: Source Separation Using Pre-learned Embeddings](https://arxiv.org/abs/2612.27694)
- [TorchCodec installation](https://github.com/meta-pytorch/torchcodec#installing-torchcodec)
