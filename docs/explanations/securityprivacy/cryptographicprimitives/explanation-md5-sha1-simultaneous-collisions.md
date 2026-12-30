---
title: Simultaneous MD5 and SHA-1 Collisions
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: Hacker News
source_url: https://github.com/kpdyer/dualcoll
date: '2026-12-29'
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# Simultaneous MD5 and SHA-1 Collisions

The `dualcoll` repository demonstrates simultaneous collisions for MD5 with SHA-1 or SHA-0. Its construction starts from an equal-length, 64-byte-aligned prefix pair that already collides under the other hash and appends identical bytes; it is not a universal arbitrary chosen-prefix attack. It is a research tool for cryptographic analysis, not a practical password-hashing or file-integrity replacement.

## What the attack does

The tool extends a known colliding prefix by appending an identical suffix that equalizes the MD5 chaining states. Because every appended byte is shared, the SHA-1/SHA-0 collision is preserved. The prefix must already collide under that other hash; arbitrary files and ordinary user passwords are not covered.

## Reproduce the research workflow

Verify the committed collision pairs without compilation:

```bash
git clone https://github.com/kpdyer/dualcoll.git
cd dualcoll
make verify
# Alternative when Poppler is unavailable:
python3 -B scripts/verify.py --no-poppler
```

For a fresh merge, build the solvers and lookup tables, then use the repository's example prefix pair:

```bash
make all tables
python3 -B scripts/merge_identical_suffix.py \
  --prefix-a examples/md5-sha1-shattered-prefix/shattered_a.bin \
  --prefix-b examples/md5-sha1-shattered-prefix/shattered_b.bin \
  --other-hash sha1 --tag shattered-merge --out-dir output/merge
```

The fresh merge requires substantial CPU work. The script writes `<tag>_a.bin` and `<tag>_b.bin` and checks the resulting MD5, other hash, and SHA-256 values itself. Do not edit binary collision data with a text editor; inspect outputs with `cmp` or a hex dump.

## Security implications

- MD5 and SHA-1 are broken for collision-resistant signatures and should not be selected for new security designs.
- A simultaneous collision does not make every use of both hashes safe. Protocols may require both to agree, but that does not restore collision resistance when both constructions are attackable.
- Preserve the chosen-prefix assumption in documentation. Otherwise the result can be overstated as a universal collision attack.
- This differs from the existing note on checksum traps: matching checksums are not proof of identical content, while deliberate collision generation additionally requires control over input.

## Verified attack constraints (2026-12-29)

- The paper defines the construction as an identical-suffix/type-3 attack: it starts with an equal-length, 64-byte-aligned full-state collision in SHA-1 or SHA-0 and then uses shared blocks. It is not a fresh arbitrary chosen-prefix attack in both hashes.
- The paper reports extensions of published collision pairs in under a minute and fresh MD5||SHA-0 colliding PDFs in under two minutes on its test setup; these are implementation measurements, not general performance guarantees.
- Legacy TLS 1.0/1.1 MD5||SHA-1 handshake combiners were deprecated by RFC 8996.

## References

- [dualcoll source repository and usage](https://github.com/kpdyer/dualcoll)
- [dualcoll paper](https://kpdyer.com/publications/dualcoll.pdf)
- [Related KB note: checksum traps](explanation-same-content-different-hashes-checksum-traps.md)
- [NIST: SHA-1 deprecation guidance](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-131Ar2.pdf)
- [RFC 8996: Deprecation of TLS 1.0 and TLS 1.1](https://www.rfc-editor.org/rfc/rfc8996)
