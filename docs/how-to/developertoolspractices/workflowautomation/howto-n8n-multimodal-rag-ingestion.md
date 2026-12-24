---
title: Normalize PDF, OCR Image, and Podcast Audio Into RAG Chunks With n8n
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/_a2d6b6a6361aff5ae214a5/skip-the-headless-browser-n8n-workflows-for-b2b-hiring-signals-and-rag-markdown-from-pdfs-images-3d6e
date: '2026-12-24'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Normalize PDF, OCR Image, and Podcast Audio Into RAG Chunks With n8n

A multimodal ingestion workflow can normalize PDFs, images, and podcast audio into one document shape without launching a headless browser for every source. The source article uses five Apify Actors through n8n HTTP Request nodes; this note focuses on the RAG ingestion branch.

## 1. Call the Actors from n8n

The article uses the synchronous Apify endpoint pattern below. Store the token in an n8n credential or environment variable, not in the workflow JSON.

```text
POST https://api.apify.com/v2/acts/haoatcloud~ACTOR_NAME/run-sync-get-dataset-items
Authorization: Bearer $APIFY_API_TOKEN
Content-Type: application/json
```

The synchronous endpoint waits up to 300 seconds and returns HTTP 408 for longer runs. Use asynchronous runs plus polling for long backfills.

## 2. Configure the three ingestion branches

PDF branch:

```json
{
  "pdfUrls": ["https://bitcoin.org/bitcoin.pdf"],
  "outputFormat": "markdown",
  "extractTables": true,
  "chunkForRag": true,
  "chunkSize": 1200,
  "chunkOverlap": 150,
  "maxPdfSizeMb": 25,
  "maxConcurrency": 3
}
```

Image OCR branch:

```json
{
  "imageUrls": ["https://tesseract.projectnaptha.com/img/eng_bw.png"],
  "languages": "eng",
  "preprocess": true,
  "includeBoundingBoxes": true,
  "includeMarkdown": true,
  "maxConcurrency": 4,
  "timeoutSecs": 30
}
```

Podcast branch:

```json
{
  "urls": ["https://librivox.org/rss/52"],
  "maxEpisodesPerFeed": 1,
  "maxDurationSeconds": 300,
  "modelSize": "tiny",
  "language": "auto",
  "useNativeTranscript": true,
  "includeSrt": true,
  "includeVtt": true,
  "includeSegments": true,
  "timeoutSecs": 280
}
```

## 3. Merge and normalize the outputs

Use a Merge node in append mode, then emit one item per document with `source_type`, `source_url`, `markdown`, `chunks`, and `metadata`.

- PDF rows already contain page-numbered chunks; keep them so citations can point to a page.
- Image rows have no chunks. Pack Markdown paragraphs into chunks of about 1,200 characters and retain `averageConfidence` for filtering.
- Podcast rows contain timestamped segments. Pack them into chunks while preserving `startSeconds` and `endSeconds` so a result can link back to the audio.

```json
{
  "source_type": "pdf",
  "source_url": "https://bitcoin.org/bitcoin.pdf",
  "markdown": "...",
  "chunks": [
    {"chunkId": "bitcoin-0001", "page": 1, "text": "Bitcoin: A Peer-to-Peer Electronic Cash System"}
  ],
  "metadata": {"status": "text_extracted", "isScannedPdf": false}
}
```

Feed `chunks[].text` into the embedding step and store the source and position fields as payload metadata.

![Diagram 1 — howto-n8n-multimodal-rag-ingestion](howto-n8n-multimodal-rag-ingestion-excalidraw-1.svg)

## Limits to plan around

- Scanned PDFs without a text layer are flagged with `isScannedPdf: true` and `textStatus: "no_text"`; they are not OCRed automatically.
- The article reports English and Simplified Chinese OCR support, a 200 MB audio-input limit, and no support for YouTube, TikTok, or Instagram pages.
- Preserve provenance and confidence metadata; do not embed low-confidence OCR output without review.

## References

- [DEV.to: Skip the headless browser — n8n workflows for RAG Markdown from PDFs, images, and podcasts](https://dev.to/_a2d6b6a6361aff5ae214a5/skip-the-headless-browser-n8n-workflows-for-b2b-hiring-signals-and-rag-markdown-from-pdfs-images-3d6e)
- [Apify API documentation](https://docs.apify.com/api/v2)
