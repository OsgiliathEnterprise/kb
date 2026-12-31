---
title: 'Windows NT 4.0 on PlayStation 2: firmware and kernel compatibility work'
diataxis: Explanation
domain: gamedev
topic: emulation
source: HackerNews
source_url: https://rgsilva.com/blog/ps2-nt/
date: '2026-12-31'
keywords:
- knowledge-base
- emulation
- gamedev
- explanations
---
# Windows NT 4.0 on PlayStation 2: firmware and kernel compatibility work

The project runs Windows NT 4.0 MIPS binaries on the PlayStation 2's R5900 CPU. It is an experimental compatibility project, not a supported installation method or production system.

![Windows NT on PS2 architecture](ps2-windows-nt-architecture.svg)

## Missing-instruction emulation

The R5900 lacks instructions required by the NT binaries, including `LL`, `SC`, `LLD`, `SCD`, `DMULT`, `DDIV`, several double-precision floating-point and coprocessor instructions, and rounding/truncation operations. The custom `r59emu` firmware catches reserved-instruction exceptions, saves CPU state, emulates the missing operation, restores state, and returns control to the guest. Supported instructions continue to run directly on the main CPU.

## Kernel and interrupt compatibility

The article describes several in-memory compatibility patches:

- Eighteen kernel locations that use R4000 software-interrupt bits are rewritten to store requests in memory and trap into firmware.
- The PS2 requires an additional `EIE` bit for interrupts; selected kernel constants are patched.
- R5900 interrupt vectors are 128 bytes away from the R4000 locations, so firmware installs and mediates its own vectors. The PS2 exposes three interrupt lines rather than eight and firmware translates priorities.
- Control registers 17–19 do not behave like the R4000 registers used for exception stack state, so selected locations are replaced with fixed memory.

The installation also requires the supplied storage, keyboard, and video drivers from an emulated floppy. The author reports testing on a SCPH-90006 console with a Kingston DataTraveler G4 16GB drive and Logitech Unifying keyboard/mouse receiver.

## Evidence limits

The author explicitly says the firmware and software are AI-assisted, non-production code and that they are not an expert on either platform. The post also mentions a custom PCSX2 version. These details explain the architecture but are not a general, reproducible installation guide.

## References

- [Original article: Running Windows NT on a PlayStation 2](https://rgsilva.com/blog/ps2-nt/)
