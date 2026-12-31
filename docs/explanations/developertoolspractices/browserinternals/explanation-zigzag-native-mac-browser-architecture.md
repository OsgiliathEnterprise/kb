---
title: 'Zigzag: a minimal native macOS browser architecture'
diataxis: Explanation
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News
source_url: https://dev.to/parasxagarwal/zigzag-a-native-mac-browser-built-by-a-student-after-arc-shut-down-5gnb
date: '2026-12-31'
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- explanations
---
# Zigzag: a minimal native macOS browser architecture

Zigzag is presented as a native macOS browser written in Swift. A vertical command bar accepts URLs, searches, and commands; links open in vertical stacks to the right instead of a horizontal tab row.

![Zigzag browser architecture](zigzag-browser-architecture.svg)

## Reported implementation

- Page layout uses **WKWebView**, with JavaScript evaluation and message passing between the native UI and web content.
- History and bookmarks are stored in a local SQLite database.
- The project is described as one Swift package with a main window controller, command parser, and web-view delegate, with under a thousand lines of core logic.
- There is no Chromium runtime, plugin system, built-in sync, profile system, or multi-process renderer architecture.
- The article reports sub-two-second startup and under 150 MB idle memory on an 8 GB Mac with Apple Silicon; these are author-reported measurements.

## Source inconsistency and security caution

The article says Zigzag does not use Chromium **or WebKit**, but immediately says it relies on **WKWebView**, which is Apple's WebKit-based component. The repository should be checked before treating that statement as accurate.

The project is new and has not undergone a formal audit according to the article. It also lacks the site isolation and separate renderer process found in hardened browsers. Use a hardened browser for banking, corporate portals, or other sensitive sessions rather than relying on the article's security assessment.

## References

- [Original DEV.to article](https://dev.to/parasxagarwal/zigzag-a-native-mac-browser-built-by-a-student-after-arc-shut-down-5gnb)
- [Zigzag source repository](https://github.com/ZigaoWang/zigzag)
- [Original EdgeStack Notes article](https://blog.omnibro.dev/posts/2026-12-30-zigzag-a-native-mac-browser-built-by-a-student-after-arc-shu.html)
