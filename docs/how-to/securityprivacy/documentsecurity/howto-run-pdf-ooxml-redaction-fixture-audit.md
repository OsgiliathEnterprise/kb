---
title: Run a Deterministic PDF and OOXML Redaction-Fidelity Audit
diataxis: How-to Guide
domain: security-privacy
topic: document-security
source: DEV.to Tech News
source_url: https://dev.to/chatjesus/testing-pdf-black-box-redaction-leaks-and-ooxml-fidelity-with-25-deterministic-fixtures-89
date: 2026-12-22
keywords:
- knowledge-base
- document-security
- security-privacy
- how-to
---
# Run a Deterministic PDF and OOXML Redaction-Fidelity Audit

A black rectangle in a PDF is a visual overlay, not proof that sensitive text was removed. The [Office & PDF Local Fidelity and Redaction Hygiene Benchmark](https://github.com/Sophon-LLC/office-pdf-local-fidelity-benchmark) provides **25 deterministic synthetic fixtures** and a Python auditor for reproducible local testing. Use synthetic canary tokens, not real user documents.

![PDF fake-redaction leak vectors](pdf-fake-redaction-leak-vectors.svg)

## 1. Generate the corpus

```bash
git clone https://github.com/Sophon-LLC/office-pdf-local-fidelity-benchmark.git
cd office-pdf-local-fidelity-benchmark
python3 scripts/generate_corpus.py
```

The corpus contains:

- 8 PDFs: hidden `/CropBox` margins, black-rectangle overlay leaks, true byte removal, unflattened `/AcroForm` values, `/Info`, and XMP metadata.
- 6 DOCX files: headings, tracked changes, comments, merged tables, CJK/Arabic RTL, and running header fields.
- 6 XLSX files: formulas, cross-sheet references, shared strings, number formats, and a checksum table.
- 5 PPTX files: slide geometry, masters/layouts, speaker notes, vector cards, and multilingual typography.

The repository describes a **Python 3.10+ standard-library, MIT-licensed** generator using deterministic synthetic `SYNTH-CANARY-*` tokens. Its unit suite checks bit-for-bit SHA-256 determinism and **25/25 ground-truth assertions**.

## 2. Run the audit

```bash
python3 scripts/audit_suite.py
```

When `qpdf`, `pdftotext`, Ghostscript, or LibreOffice is on `PATH`, the auditor adds syntax and text-extraction cross-checks. Optionally test headless LibreOffice round-trips across the 17 OOXML fixtures:

```bash
python3 scripts/audit_suite.py --roundtrip-soffice
```

Run the repository's determinism and ground-truth tests:

```bash
python3 -m unittest discover -s tests -v
```

## 3. Interpret the CLI remediation matrix

For the overlay-leak fixture `PDF-02`, the article reports:

| Command | Result | Why |
|---|---|---|
| `qpdf --linearize` | **LEAKS 100%** | Linearization preserves the underlying text stream. |
| `gs -sDEVICE=pdfwrite` | **LEAKS 100%** | Vector re-distillation preserves the hidden text bytes. |
| `gs -sDEVICE=pdfimage24` | **CLEAN** | Rasterization removes the hidden text stream, but sacrifices selectable text and may reduce fidelity. |

On the uncompressed-stream fixture `PDF-08`, `qpdf --stream-data=compress --object-streams=generate` reduced the file by **80.2%** (5,052 B to 1,001 B) while preserving its contents. Lossless compression is not redaction.

Do not treat `qpdf --linearize` or `gs -sDEVICE=pdfwrite` as redaction. Verify the output with independent extractors and inspect metadata, annotations, form values, and prior revisions. qpdf's documentation says even an invocation with no transformation options may structurally reorganize the file and remove orphaned objects; that is not a redaction guarantee. With `--replace-input`, warnings can leave the original as `infile.~qpdf-orig`, so never use an in-place rewrite as sanitization. When processing untrusted PDFs with Ghostscript, follow its documented sandbox and batch flags such as `-dSAFER -dBATCH -dNOPAUSE`, and use a raster output device when burn-in is the intended goal. For the broader threat model and true pixel burn-in pipeline, see [Why Black Boxes Over PDF Text Are Not Redaction](../../../explanations/securityprivacy/documentsecurity/explanation-pdf-fake-redaction-and-local-pixel-burnin.md).

## References

- [Original DEV.to article](https://dev.to/chatjesus/testing-pdf-black-box-redaction-leaks-and-ooxml-fidelity-with-25-deterministic-fixtures-89)
- [Benchmark repository](https://github.com/Sophon-LLC/office-pdf-local-fidelity-benchmark)
- [CLI remediation matrix](https://github.com/Sophon-LLC/office-pdf-local-fidelity-benchmark/blob/main/results/CLI-REMEDIATION-MATRIX.md)
- [qpdf command-line documentation](https://qpdf.readthedocs.io/en/latest/cli.html)
- [Ghostscript: Using Ghostscript](https://ghostscript.readthedocs.io/en/latest/Use.html) — command-line, rasterization, and sandbox examples.
