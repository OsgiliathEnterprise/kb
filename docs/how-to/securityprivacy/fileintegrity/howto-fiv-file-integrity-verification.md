---
title: Verify file integrity and manifest authenticity with fiv
diataxis: How-to Guide
domain: security-privacy
topic: file-integrity
source: DEV.to Tech News
source_url: https://dev.to/khushi_chaudhary/-why-file-integrity-verification-matters-29c1
date: '2026-12-31'
keywords:
- knowledge-base
- file-integrity
- security-privacy
- how-to
---
# Verify file integrity and manifest authenticity with fiv

`fiv` is a Python 3.10+ zero-dependency CLI described in the article. It streams file hashes, writes a JSON baseline, signs canonical manifest bytes with HMAC-SHA256 into a detached `.sig` file, and compares files against that baseline.

![fiv manifest verification flow](fiv-manifest-verification.svg)

## Procedure from the article

```bash
git clone https://github.com/chkhushi06226-maker/FILE-INTEGRITY-VERIFICATION.git
cd FILE-INTEGRITY-VERIFICATION
pip install -e .

fiv init ./my-folder --algo sha256 --ignore "*.log"
export FIV_SIGNING_KEY="your-secret-key"
fiv sign ./my-folder/.integrity.json
fiv check-sig ./my-folder/.integrity.json
fiv verify ./my-folder --verbose
```

Optional commands produce HTML or CSV reports, diff two baselines, find duplicates, or poll with `fiv watch ./my-folder --interval 2.0`.

## Implementation details

- Files are read in **64 KiB (`65536`-byte) chunks**, keeping memory use bounded.
- Digest comparisons use `hmac.compare_digest`.
- Canonical JSON uses sorted keys, compact separators, and UTF-8 encoding before HMAC-SHA256 signing.
- `--quick` skips re-hashing when both size and `mtime_ns` match; omit it for full cryptographic verification.
- Exit codes are **0** for clean/valid, **1** for drift or invalid signature or duplicates, and **2** for invalid arguments, missing files or keys, or malformed manifests.

A detached HMAC protects the baseline only while the signing key remains secret; symmetric HMAC does not provide asymmetric non-repudiation. Metadata-only quick checks are not proof of content integrity.

The package and commands were not executed during this KB update; run the repository's test suite before relying on them.

## References

- [Original article: Why File Integrity Verification Matters](https://dev.to/khushi_chaudhary/-why-file-integrity-verification-matters-29c1)
- [FILE-INTEGRITY-VERIFICATION repository](https://github.com/chkhushi06226-maker/FILE-INTEGRITY-VERIFICATION)
