---
title: 'Dolphin 2612: JIT cache invalidation and Adreno shader workaround'
diataxis: Explanation
domain: gamedev
topic: emulation
source: HackerNews
source_url: https://dolphin-emu.org/blog/2026/12/25/dolphin-progress-report-release-2612/
date: '2026-12-27'
keywords:
- knowledge-base
- emulation
- gamedev
- explanations
---
# Dolphin 2612: JIT cache invalidation and Adreno shader workaround

Dolphin 2612 combines CPU-emulation performance work with a graphics-driver workaround. The report's main technical theme is JIT recompilation stutter: Dolphin translates GameCube/Wii PowerPC code into host x86-64 or ARM code, and newly needed blocks can pause frame delivery while they are recompiled.

![Dolphin 2612 JIT block-cache invalidation](dolphin-2612-jit-cache.svg)

## Why cache invalidation caused stutter

The JIT keeps translated blocks in a block cache. Proper PowerPC code uses `icbi` when replacing code so the instruction cache does not retain stale instructions; Dolphin uses that instruction to invalidate its own translated blocks. Some games did not use `icbi` correctly because the real console's small caches could hide the mistake.

Dolphin historically also invalidated blocks on `dcbf`, which flushes the data cache rather than the instruction cache. That compatibility workaround kept several Artificial Mind and Movement games working. NBA Live 2005 and NBA Live 06 instead issued `dcbst` across much of the 24 MiB main RAM; under the old workaround, that could invalidate every translated block and force repeated retransilation.

Release 2612 removes `dcbst` invalidation. The report says this eliminates the NBA Live stutters without breaking the Artificial Mind and Movement games. This is a source-reported outcome, not an independent benchmark.

## JIT data-structure optimizations

- **Trampoline information:** Dolphin replaces per-instruction map insertion with a `std::map` whose values are `std::vector` entries. A whole block is translated into one vector, so the map is inserted once per block; lookup within the small vector is a linear search. The x86-64 full-MMU `std::unordered_map` was also removed.
- **Lazy bitsets:** three optimization sets use lazy memory-region-backed bit sets. The address-space calculation is 384 MiB for the 32-bit PowerPC instruction space, but host RAM is allocated only where bits are set. The report estimates about a 1% stutter improvement.
- **Register cache:** on x86-64, array-of-structs storage is changed to struct-of-arrays storage with compact bit sets. Common operations such as flushing can then use bitwise operations instead of iterating over guest registers.

## Adreno TEV shader workaround

Dolphin translates the GameCube/Wii Texture Environment unit into specialized GLSL shaders. On affected Qualcomm Adreno drivers, the shader compiler miscompiled expressions containing `int3(0, 0, 0)` used as a color input, corrupting colors. The workaround passes the value at runtime so the compiler cannot prove it is constant zero. The report estimates a roughly 2% performance penalty and says the workaround remains faster than Turnip in most affected games and much faster than Ubershaders at high resolutions.

The same release also routes integrated GBA audio to secondary outputs on desktop Qt, allows custom Android graphics drivers regardless of GPU vendor, adds Android global hotkeys, and makes Vulkan the default Linux graphics backend.

## Security-incident context

Dolphin's report says a developer email account was compromised through its web host, that its forum copy of MyBB used MD5 password hashing before being changed to a modern algorithm, and that forum users must reset passwords. It says wiki password changes are recommended and that Dolphin downloads are hosted on a separate unaffected server.

The hosting provider's bulletin is more specific about the provider-wide incident: profile data and secrets were accessible, secrets were targeted for extraction, and successful unauthorized webmail logins were observed, while no retrieval of customer files or databases was observed. Therefore, Dolphin's statement that there was no indication that user data was compromised should be read as a project-specific statement, not as a provider-wide assurance. Forum users should follow the reset instructions and rotate reused passwords.

## References

- [Dolphin Progress Report: Release 2612](https://dolphin-emu.org/blog/2026/12/25/dolphin-progress-report-release-2612/)
- [Dolphin change 2609-242: stop invalidating the instruction block cache with `dcbst`](https://dolphin-emu.org/download/dev/master/2609-242/)
- [Dolphin change 2609-57: Adreno TEV zero-input miscompilation workaround](https://dolphin-emu.org/download/dev/master/2609-57/)
- [AlwaysData security bulletin for the December 15 intrusion](https://help.alwaysdata.com/en/blog/2026-12-18-security-bulletin-december-15-intrusion/)
