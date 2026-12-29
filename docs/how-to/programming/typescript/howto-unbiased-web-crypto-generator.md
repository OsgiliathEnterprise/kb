---
title: Unbiased Offline Password, Passphrase, and PIN Generation with Web Crypto
diataxis: How-to Guide
domain: programming
topic: typescript
source: lee_82 (DEV.to)
source_url: https://dev.to/lee_82/stop-using-mathrandom-length-building-an-unbiased-offline-password-passphrase-pin-23bj
date: '2026-12-29'
keywords:
- knowledge-base
- typescript
- programming
- how-to
---
# Unbiased Offline Password, Passphrase, and PIN Generation with Web Crypto

Use a cryptographically secure random source and rejection sampling rather than `Math.random()` or directly reducing a `Uint32Array` value with `% charset.length`. The latter can introduce modulo bias when the alphabet size does not divide 2^32. For example, the article uses an 87-character alphabet: 2^32 mod 87 is 16, so a direct remainder maps some characters with slightly higher probability.

## Diagram

![Unbiased Web Crypto rejection-sampling flow](howto-unbiased-web-crypto-generator.svg)

## 1. Draw an unbiased integer

```ts
export function randomInt(max: number): number {
  if (max <= 1) return 0
  const limit = Math.floor(0x100000000 / max) * max
  const buf = new Uint32Array(1)
  while (true) {
    crypto.getRandomValues(buf)
    if (buf[0]! < limit) return buf[0]! % max
  }
}
```

`crypto.getRandomValues()` supplies values from the operating system CSPRNG. Values greater than or equal to `limit` are discarded and redrawn. The accepted range `[0, limit)` is an exact multiple of `max`, making each remainder equally likely. This is rejection sampling, not a statistical correction applied after generation.

## 2. Shuffle required character sets

Draw the required characters from each selected set first, fill the remaining positions from the combined pool, and then shuffle. A naive approach that puts guaranteed characters at indices 0–3 leaks positional structure. Use the same unbiased integer function for an unbiased Fisher–Yates shuffle:

```ts
for (let i = chars.length - 1; i > 0; i--) {
  const j = randomInt(i + 1)
  ;[chars[i], chars[j]] = [chars[j]!, chars[i]!]
}
```

The shuffle changes positions without changing the selected character multiset.

## 3. Preserve uniform PINs and report entropy

Generate each PIN digit independently with `randomInt(10)`. This preserves all 10^n combinations, including PINs with leading zeroes such as `048291`; converting the PIN to a number can discard that leading-zero representation.

The article's entropy estimates are:

- Random mode: `length * Math.log2(poolSize)`; an 87-character pool adds about 6.44 bits per character.
- Passphrase mode: `wordCount * Math.log2(804)` (about 9.65 bits per word), plus an optional two-digit suffix (about 6.64 bits).
- PIN mode: `digits * Math.log2(10)` (about 3.32 bits per digit).

These estimates assume the stated uniform draws and pool sizes. They do not by themselves prove that a password policy, word list, or implementation is secure.

## 4. Audit offline behavior

HTTPS encrypts transport; it does not prevent a server-side generator from logging secrets. For a browser tool, the article recommends these checks:

1. In DevTools → Network, clear the log, generate 100 passwords, and verify that there are zero outgoing requests.
2. In Sources, search the loaded bundle for `getRandomValues` to confirm that the CSPRNG drives the generator rather than `Math.random()`.
3. After the page has loaded, switch to Airplane Mode and check whether all generation modes and the 804-word list still work locally.

These are audit instructions, not a claim that a particular generator was tested here. If exporting a plaintext `.txt` batch, import it into a vault or provisioning script and delete the unencrypted file promptly.

## References

- [DEV.to: Stop Using Math.random() % length — unbiased offline generation with Web Crypto](https://dev.to/lee_82/stop-using-mathrandom-length-building-an-unbiased-offline-password-passphrase-pin-23bj)
- [DevKitPad Local Random Password Generator](https://devkitpad.com/password-generator?utm_source=dev.to)
