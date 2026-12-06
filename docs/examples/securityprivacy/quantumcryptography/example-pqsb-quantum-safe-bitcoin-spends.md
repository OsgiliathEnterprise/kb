---
title: 'Practical Quantum Safe Bitcoin (PQSB): PoW-Locked Spends, Security Levels,
  and Mainnet Proof Points'
diataxis: Example
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://github.com/EspressoSystems/PQSB
date: 2026-12-06
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- examples
---
# Practical Quantum Safe Bitcoin (PQSB): PoW-Locked Spends, Security Levels, and Mainnet Proof Points

**PQSB (EspressoSystems, Dec 2026)** answers the concrete question raised by the 256-bit-ECC break rumors ([Bits-of-Security Arithmetic of the December 2026 ECC Rumor](../../../explanations/securityprivacy/quantumcryptography/explanation-ecc-n-over-3-security-margin-december-2026.md)): if secp256k1's ~128-bit security has dropped to a state-actor budget, how do you hold Bitcoin anyway? The scheme does **not** replace ECDSA with a PQ signature. Instead a coin is locked behind a **proof-of-work puzzle sized to the desired classical forgery target**: spending requires running ~2^k solver trials, so forging a spend costs the attacker the same work. Signing time becomes a tunable dial traded against forgery resistance.

## What the repo contains

- `Paper/` — the *Practical Quantum Safe Bitcoin* paper
- `pqai-btc-everything/` — reference implementation: Python 3.12+ tools (no pip packages), C solver (CPU, Metal on Apple silicon, CUDA when `nvcc` is present), Rust consensus verifier
- `pqsb-lean/` — Lean 4 formalization of the paper's mathematical results
- Explorer at `quantum.espressosys.com`

Two spend types:

| Mode | Substrate | Levels (classical forgery bits) | Relay status |
| --- | --- | --- | --- |
| **Legacy PQSB** | Legacy Bitcoin Script | 7 levels, 92–140 | non-standard |
| **SegWit PQSB** | P2WSH (SegWit v0) | 6 levels, 64–95 | fits standard mempool relay limits — any node relays it |

## Measured signing work (from the README benchmarks)

- **Legacy PQSB @ 124-bit target**: ~2^28.7 expected solver trials; 30 spends averaged **0.76 s on one RTX 5090**, ~24 s on a MacBook M3 GPU, ~41 s on four x86 cores with SHA extensions. **A 124-bit spend was mined on mainnet in block 978,560.**
- **Legacy PQSB @ ~132-bit target**: ~2^35.2 trials — ~9 s expected on an RTX 5090, ~12 minutes on the M3 GPU. This is the explicit security/work dial in action (8 bits more security ≈ 128x more trials).
- **SegWit PQSB @ 80-bit target**: ~2^31.8 trials — ~1 s on an RTX 5090 (10 regtest spends: 0.09–2.21 s), ~72 s on the M3 GPU. Mainnet proof points: a 91-bit spend in block **978653**, an 88-bit spend in block **978,542**, an 80-bit spend in block **978,456**.

The economic reading: under the rumored N/3 attack model (secp256k1 at ~85 bits), a SegWit PQSB spend at an 88–91-bit forgery target makes forging strictly *more* expensive than the rumored curve break, with GPU-class signing times users can actually tolerate.

## Reproduce it

Requirements: Python 3.12+ (no packages), a C compiler, Rust (rustup). Windows: WSL2 with Ubuntu 24.04+; Linux NVIDIA: install the CUDA toolkit (never a Linux driver inside WSL2) and keep `/usr/local/cuda/bin` on PATH before `solver/build.sh`.

```bash
git clone https://github.com/EspressoSystems/PQSB.git
cd PQSB/pqai-btc-everything/implementation-app
solver/build.sh                           # CPU; Metal on Apple silicon; CUDA if nvcc found
(cd verifier && cargo build --release)    # Bitcoin Core's consensus library

python3 tools/pqsb_app.py                 # browser builder on 127.0.0.1
python3 tools/pqsb_cli.py                 # same flow in the terminal (q quits, rerun resumes)

# Regtest demos first — needs Bitcoin Core's bitcoind on BITCOIN_BIN:
export BITCOIN_BIN=/path/to/bitcoin/bin
python3 -m qsb2 p2wsh demo --level 64 --real    # SegWit PQSB real lengths: ~1 s on CPU
python3 -m qsb2 legacy demo --level 124 --D 58  # Legacy at low-work length: seconds
python3 -m qsb2 legacy demo --level 124 --D 56  # Legacy real lengths: seconds on GPU
python3 tests/run.py --regtest                   # every demo the tests run

# Lean formalization
cd ../../pqsb-lean && lake exe cache get && lake build
```

Operational rules baked into the tools: each payment needs a **fresh set of secrets** (the builder creates one vault per spend and tracks them); `lock.json` holds the secrets, written mode 600 — never commit or transmit it; **a lock is single-use** — the tools refuse a second, different spend because publishing two openings is itself a leak. New vaults default to 80 bits (SegWit) and 124 bits (Legacy). Puzzle computation is separate from Bitcoin transaction fees.

## Caveats before trusting it with real coins

- Young project: 2 commits, **1 contributor**, 66 stars, no releases as of 2026-12-06 — treat as research-grade, despite the mainnet proofs and Lean formalization.
- Security is *classical* PoW-based: it defends against an attacker with GPUs/ASICs, **not** against a cryptographically relevant quantum computer running Shor on top of the puzzle — the PoW target must exceed the attacker's expected curve-break cost, and quantum PoW speedups (Grover's quadratic factor) shrink the margin.
- Legacy mode spends are non-standard transactions; for anything that must propagate reliably, prefer SegWit PQSB.

## See also

- [Bits-of-Security Arithmetic of the December 2026 ECC Rumor](../../../explanations/securityprivacy/quantumcryptography/explanation-ecc-n-over-3-security-margin-december-2026.md) — Justin Drake's $10M threshold this scheme addresses
- [The P-256 Break Rumors of December 2026](../../../explanations/securityprivacy/quantumcryptography/explanation-p256-break-what-is-known-december-2026.md) — what is actually known about the curve break

## References

- [EspressoSystems/PQSB — GitHub repository and README](https://github.com/EspressoSystems/PQSB)
- [PQSB benchmarks — BENCHMARKS.md](https://github.com/EspressoSystems/PQSB/blob/main/pqai-btc-everything/BENCHMARKS.md)
- [PQSB explorer](https://quantum.espressosys.com)
- [PQSB implementation README — how to spend](https://github.com/EspressoSystems/PQSB/blob/main/pqai-btc-everything/implementation-app/README.md)
