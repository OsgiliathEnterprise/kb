---
title: Validate Excel equipment-checklist rows before Word and PDF generation
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/docxforgepro/how-to-create-equipment-checklists-with-photos-and-pdf-output-3jd4
date: '2026-12-26'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Validate Excel equipment-checklist rows before Word and PDF generation

The article generates equipment checklists by combining an Excel workbook, a Word template, and photographs. It then produces DOCX and PDF output through a VBA macro named `GenerateEquipmentChecklistBatch`. The important design is to validate the workbook's A–R columns before document generation.

## Row contract and validation rules

- **A–F:** `ChecklistID` (unique per check event), `EquipmentID` (stable asset ID, repeatable across check dates), equipment name, location, displayed check date, and inspector name.
- **G–J:** four checks must be exactly `PASS`, `FAIL`, or `N/A`; reject blanks, lowercase values, synonyms, and formula errors.
- **K:** overall result. Any `FAIL` means `FAIL`; with no `FAIL`, at least one applicable check means `PASS`; all `N/A` is invalid.
- **L:** follow-up comment.
- **M–P:** two photo file/caption pairs; the two image filenames must be distinct, and missing or duplicate files must be rejected before generation.
- **Q–R:** unique Windows-safe filename stem and `READY`, `HOLD`, or `DONE` status. `DONE` means generation finished, not that operations approved the checklist.

## Generation procedure

1. Review each row and reject invalid vocabulary or missing values.
2. Preflight duplicates, missing photos, unsafe output filenames, and existing output files.
3. Create an `InputSnapshot` of the workbook, template, and photos.
4. Recheck A–R after any manual edit so the snapshot and generation inputs cannot diverge.
5. Fill Word bookmarks, embed images, validate the document, and stage non-empty DOCX and PDF outputs.
6. Save `DONE` only after output validation; route exceptions to a separate review status.

The documented folders are `Assets\Photos` for photographs and `Templates\StandardEquipmentChecklist.docx` for the template. The sample checks are examples only, not a safety standard; a qualified equipment owner must approve the actual checklist.

## References

- [DocxForge: equipment checklists with photos, Word, Excel, and PDF](https://dev.to/docxforgepro/how-to-create-equipment-checklists-with-photos-and-pdf-output-3jd4)
