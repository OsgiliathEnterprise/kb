---
title: 'Bookworm: browser-local 3D reader architecture and storage boundaries'
diataxis: Explanation
domain: developer-tools-practices
topic: browser-internals
source: HackerNews
source_url: https://github.com/resarytrew/bookworm
date: '2026-12-26'
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- explanations
---
# Bookworm: browser-local 3D reader architecture and storage boundaries

Bookworm is a browser-based 3D reader for **PDF, EPUB, FB2, TXT, and CBZ** files, with page turning, annotation, adjustable lighting, and an optional synchronized bookshelf. The repository documentation provides enough implementation detail to understand its architecture without treating the project as a generic PDF viewer.

## Architecture

- **PDF.js** supplies PDF page images and text coordinates.
- A shared page-layout engine paginates EPUB, FB2, and TXT content and fits CBZ images to the page; all five formats share the page store and Three.js scene.
- **Three.js** renders the book and desk.
- A **React reader** shares highlighting, underlining, sketching, notes, and navigation across editions.
- The static edition stores books and annotations in **IndexedDB** in the current browser profile.
- The synchronized edition encrypts files, metadata, and annotations with **AES-GCM** before sending them to Firestore.
- The self-hosted server edition uses **Drizzle and PostgreSQL**, configured through `DATABASE_URL`.

![Diagram 1 — explanation-bookworm-pdf-reader-architecture](explanation-bookworm-pdf-reader-architecture-excalidraw-1.svg)

## Development and deployment details

The documented development flow uses Node.js 24 and npm:

```bash
git clone https://github.com/resarytrew/bookworm.git
cd bookworm
npm ci
npm run dev
```

The repository also documents `npm test`, `npm run typecheck`, `npm run build:pages`, and `npm run build`. A production server deployment requires a PostgreSQL `DATABASE_URL`, the initial SQL migration, `npm run build`, and `npm start`.

## Security and evidence boundaries

Cloud sync is opt-in. The library code and personal link are credentials: they grant access, including deletion, and there is no account recovery. Browser storage eviction or clearing site data can remove the local library, so independent backups remain necessary. The documentation states a **120 MB per-book limit**, subject to available browser storage; EPUB and CBZ archives can contain up to 12,000 entries and 384 MiB of uncompressed data. Use DRM-free files and remove password protection before importing PDFs.

These are repository-documented properties, not results from an independent security audit. Treat the cloud access model and encryption claims as implementation claims to verify for your deployment.

## References

- [Bookworm source repository and README — original RSS article](https://github.com/resarytrew/bookworm)
- [Bookworm live reader](https://resarytrew.github.io/bookworm/)
- [PDF.js documentation](https://mozilla.github.io/pdf.js/)
- [Three.js documentation](https://threejs.org/docs/)
