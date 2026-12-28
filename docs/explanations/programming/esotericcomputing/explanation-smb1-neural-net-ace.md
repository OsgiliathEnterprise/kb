---
title: Running a Tiny Neural Network Inside Super Mario Bros. via ACE
diataxis: Explanation
domain: programming
topic: esoteric-computing
source: HackerNews
source_url: https://echo.ls/smb1-ace/
date: 2026-12-28
keywords:
- knowledge-base
- esoteric-computing
- programming
- explanations
---
# A neural network inside Super Mario Bros.

A memory-corruption bug in World 1-2 of *Super Mario Bros.* (1985) permits arbitrary code execution (ACE) using only controller inputs. Mikola Lysenko used the exploit in a 3,416-frame speedrun TAS with a record of 0:56.839, discovering it with the `ratnes` NES emulator built on the Rattle language.

Will Echols used Gemini 4 Neon to construct controller-input sequences that insert a neural network into the game's RAM. The network reads live game state inside the unmodified game loop and then halts; the model plays World 1-1 autonomously.

## The model is extremely small

The reported transformer has:

- one layer and one attention head;
- a causal decoder-only architecture;
- embedding width `D = 4`;
- feed-forward hidden width `FF = 12`;
- context window `T = 8`;
- vocabulary size `V = 32`.

The complete upload occupies 1,797 bytes of the NES's 2,048-byte CPU RAM in eight non-contiguous segments. The W4A8 weights occupy 284 bytes. This is a proof of concept constrained by a specific exploit and the NES memory map, not a general-purpose neural-network implementation.

![Controller-driven ACE injects computation into NES RAM](explanation-smb1-neural-net-ace.svg)

## Why it matters

The demonstration shows that a game's RAM can be used as both program storage and computational state when an ACE primitive is available. It also illustrates how emulator tooling and mathematical analysis of speedruns can enable unusual software constructions. The claims are source-reported; the article links to the emulator and social posts rather than providing a reproducible model implementation.

## References

- [Original technical report](https://echo.ls/smb1-ace/)
- [ratnes NES emulator](https://github.com/mikolalysenko/ratnes)
- [Rattle language](https://github.com/anthropics/rattle)
