---
title: Build an n8n AI Invoice Extractor for Gmail PDFs and Google Sheets
diataxis: Tutorial
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/n8nopsstudio/build-an-n8n-ai-invoice-extractor-auto-parse-gmail-pdfs-to-google-sheets-for-0001invoice-1i3i
date: '2026-12-25'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- tutorials
---
# Build an n8n AI Invoice Extractor for Gmail PDFs and Google Sheets

This tutorial builds a four-stage workflow: a PDF invoice arrives in Gmail, n8n extracts its text, an AI Agent returns typed JSON, and a row is appended to Google Sheets. The source article targets **n8n v1.70+** and uses built-in nodes rather than a custom OCR service.

![Diagram 1 — tutorial-n8n-ai-invoice-extractor](tutorial-n8n-ai-invoice-extractor-excalidraw-1.svg)

## 1. Configure the Gmail Trigger

Add **Gmail Trigger** (`gmailTrigger` v1.3):

- Set **Simplify** off so attachments remain available as binary data.
- Use a search such as `has:attachment filename:pdf invoice`.
- Enable **Download Attachments**.

Broaden the query to `(invoice OR receipt OR billing)` if the mailbox also receives receipts.

## 2. Extract the PDF text

Add **Extract from File** (`extractFromFile` v1.1):

- Set **Operation** to `Extract From PDF`.
- Set **Input Binary Field** to `attachment_0`.
- Use the resulting `text` field as the model input.

## 3. Connect the AI Agent and structured parser

Add an **AI Agent** (`agent` v2.2) with this prompt:

```text
=Extract vendor, invoice number, ISO date, currency, total amount, and category from this invoice:

{{ ($json.text || '').slice(0, 6000) }}
```

The slice bounds token use for long documents. Use a system message asking for accurate structured fields, pure numbers for `total_amount`, `YYYY-MM-DD` for `invoice_date`, and only valid JSON.

Enable **Require Specific Output Format**. Connect:

- **OpenAI Chat Model** (`lmChatOpenAi` v1.2), using `gpt-4.1-mini` and temperature `0.1` in the source workflow.
- **Structured Output Parser** (`outputParserStructured` v1.3), with a schema defined below.

The parser returns the object under `output` in the source workflow.

## 4. Append to Google Sheets

Add **Google Sheets** (`googleSheets` v4.7), operation **Append Row**. Create the headers first and map the parsed fields:

```text
Vendor          = {{ $json.output.vendor_name }}
Invoice_Number  = {{ $json.output.invoice_number }}
Invoice_Date    = {{ $json.output.invoice_date }}
Currency        = {{ $json.output.currency }}
Total           = {{ $json.output.total_amount }}
Category        = {{ $json.output.expense_category }}
```

## JSON schema

```json
{
  "type": "object",
  "properties": {
    "vendor_name": { "type": "string" },
    "invoice_number": { "type": "string" },
    "invoice_date": { "type": "string" },
    "currency": { "type": "string" },
    "total_amount": { "type": "number" },
    "expense_category": { "type": "string" }
  },
  "required": [
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "currency",
    "total_amount",
    "expense_category"
  ]
}
```

Typing `total_amount` as a number prevents values such as `"$1,234.50"` from becoming text that cannot be summed reliably.

## Add a human-review path

For a production ledger, extend the schema with `subtotal`, `tax_amount`, a fixed category enum, `needs_human_review`, and `review_reason`. A useful rule is:

```text
Flag needs_human_review = true if total_amount is 0,
subtotal + tax does not reconcile with total_amount by more than 1%,
or invoice_number is missing.
```

Route flagged rows to a review queue instead of writing them as clean financial data.

## Common failure modes

- Gmail's first attachment is commonly `attachment_0`, not `data`; inspect the item's Binary tab if extraction cannot find it.
- Split multiple PDFs in one email into separate items before extraction.
- Scanned PDFs may have no text layer. Test `($json.text || '').trim().length` and route empty results to OCR or manual review.
- Keep the model temperature low and explicitly request ISO dates and currency codes.
- Match sheet headers exactly; Append Row maps by column name.

The article estimates about **$0.0013 per invoice** for its model and token assumptions. Treat that as an estimate to validate against the actual account and document lengths, not a guaranteed cost.

## Related notes

- `howto-n8n-multimodal-rag-ingestion.md` — PDF/OCR normalization for retrieval pipelines.
- `howto-self-host-n8n-vps-docker-compose.md` — running n8n in a self-hosted deployment.

## References

- [DEV.to: Build an n8n AI Invoice Extractor](https://dev.to/n8nopsstudio/build-an-n8n-ai-invoice-extractor-auto-parse-gmail-pdfs-to-google-sheets-for-0001invoice-1i3i)
- [n8n documentation](https://docs.n8n.io/)
