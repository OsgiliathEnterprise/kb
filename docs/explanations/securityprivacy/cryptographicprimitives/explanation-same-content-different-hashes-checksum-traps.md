---
title: The Same File Has Four Different Hashes, and None of Them Is Wrong
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: DEV.to Tech News
source_url: https://dev.to/zhihu_wu_dea1d82af01a04d7/the-same-file-has-four-different-hashes-and-none-of-them-is-wrong-1ac1
date: 2026-12-02
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# The Same File Has Four Different Hashes, and None of Them Is Wrong

You copy a file, hash both sides, and the strings don't match. Most of the time the file is fine — the *string* is not. A cryptographic digest is a perfect function of its input bytes; when "identical" content yields different digests, something changed the bytes or the representation between hashing and comparison. Four recurring failure modes (all verified in shell and Python 3):

## 1. Line endings are bytes, and editors hide them

```sh
printf 'a\n'   > lf.txt     # 60b725f10c9c85c70d97880dfe8191b3
printf 'a\r\n' > crlf.txt   # 933222b19ff3e7ea5f65517ea1f7d57e
```

Both files show a single line `a` in any editor. The digests share nothing. Git's `core.autocrlf`, a Windows editor's save, and `sed -i` on a mounted volume all rewrite these bytes without changing what you see. **If a checksum fails only on the machine that edits the file, suspect the line ending before you suspect the transfer.**

## 2. The shell adds a byte you did not type

```sh
printf abc | md5   # 900150983cd24fb0d6963f7d28e17f72
echo   abc | md5   # 0bee89b07a248e27c83fc3d5951213c1
```

`echo` appends a newline, `printf` does not. Same three characters, two unrelated digests — and `hashlib.md5(b'abc').hexdigest()` matches only the first. The same effect shows up in code: reading a file as **text** instead of **bytes** normalizes CRLF to LF, so two code paths hashing "the same file" hash different byte strings. On a file containing `line1` + CRLF + `line2`, a binary read and a text-mode read give entirely different digests.

## 3. One digest, three strings

The digest is fixed; how you print it is not:

```
hex     900150983cd24fb0d6963f7d28e17f72
base64  kAFQmDzST7DWlj99KOF/cg==
upper   900150983CD24FB0D6963F7D28E17F72
```

All three are the same 128 bits. Tool output adds decoration as well: `md5sum` prints `hash filename`, `openssl dgst` prints `(stdin)= hash`. Store one of those lines raw in a database column and every later comparison fails for a reason nobody thinks to check.

## 4. Storing the digest as a number eats leading zeros

`sha256("39")` starts with `0b918943df09…`. Parse it as an integer, store it, format it back, and you get `b918943df096…` — 63 characters instead of 64, no error anywhere. **A hex digest is a fixed-width string, not a number.** Check the length before you compare, and distrust any database column that lets the width change.

## The debug order that saves time

When a checksum mismatch appears, walk this sequence:

1. **Length** — is the digest the expected width? (Catches numeric storage / truncation.)
2. **Case** — lowercase vs uppercase hex.
3. **Encoding** — hex vs base64, stray decoration (`hash filename`).
4. **Bytes** — line endings, trailing newlines from `echo`, text-mode normalization.

Rules of thumb: normalize both sides to lowercase hex, always hash files in binary mode, and never compare a digest against a line that still has a filename attached.

## References

- [The Same File Has Four Different Hashes, and None of Them Is Wrong (DEV.to)](https://dev.to/zhihu_wu_dea1d82af01a04d7/the-same-file-has-four-different-hashes-and-none-of-them-is-wrong-1ac1)
