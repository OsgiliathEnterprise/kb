---
title: UTF-8 Mojibake in Game Localization — Detection Patterns and Fallback Strategy
diataxis: Explanation
domain: software-development
topic: internationalization
source: DEV.to Tech News
source_url: https://dev.to/eon8games/i-shipped-my-solo-mobile-games-in-30-languages-and-app-store-review-caught-the-mojibake-i-missed-1dmh
date: 2026-12-02
keywords:
- knowledge-base
- internationalization
- software-development
- explanations
---
# UTF-8 Mojibake in Game Localization — Detection Patterns and Fallback Strategy

A solo developer shipped three mobile games in 30 languages. The automatic translation checks all passed — until App Store review flagged more than 60 garbled lines with accented letters in one game. The lesson: **placeholder/missing-line checks do not catch encoding corruption**, because mojibake preserves the string's structure while mangling its characters.

## Why ship 30 languages from day one

The store displays a game to the whole world regardless of what it speaks, so a Korean-only game is already international in exposure. The shipped set: Korean, English, Japanese, Traditional Chinese, German, French, Spanish, Brazilian Portuguese, Italian, Russian, Ukrainian, Polish, Czech, Hungarian, Romanian, Greek, Dutch, Swedish, Norwegian, Danish, Finnish, Turkish, Arabic, Hebrew, Hindi, Thai, Vietnamese, Indonesian, Malay, Filipino. (Chinese ships Traditional only.)

## Fallback mapping for languages not in the list

When a player's language isn't one of the 30, fall back to the *second language people commonly read in that region*, not blindly to English:

- Belarus and Kazakhstan → Russian
- Slovakia → Czech
- Moldova → Romanian
- French-speaking Africa → French
- Nothing fits → English

This is a content decision worth documenting per game; "closest by script/family" is usually better than the store's default English fallback.

## The translation pipeline

All text lives in one table. The flow: pull source text from the table → write a short rules sheet + glossary → translate everything in one batch through an AI API → run automatic checks for (a) missing lines, (b) broken placeholders like `{0}` or tags, (c) leftover source language. That pipeline is solid — and still missed the encoding bug, because mangled UTF-8 keeps placeholders intact.

## Mojibake detection: search for the byte patterns of mangled UTF-8

Since the incident, the check also scans every language for the tell-tale sequences that appear when UTF-8 bytes are misread (classically as Latin-1/CP1252):

- `U+FFFD` replacement character (`\uFFFD`)
- `â€` — the start of a mangled 3-byte UTF-8 sequence (e.g. an em dash or curly quote read byte-by-byte)
- `Ã©` — accented Latin letters double-encoded (UTF-8 bytes interpreted as Latin-1, then re-encoded)
- `Ăź` and similar high-Latin diacritic pairs

Rule of thumb: any string containing `â€`, `Ã`, or `U+FFFD` in a game that should not contain them is encoding corruption, not content — flag it for every locale, not just accented ones.

## Don't trust the automatic check alone

Passing the check doesn't count as done. For every language: open the main screens and look for source-language text that slipped through, and walk the first-time player path (prologue + tutorial) separately — that's where a garbled string is most visible to reviewers and players alike.

## References

- [I shipped my solo mobile games in 30 languages, and App Store review caught the mojibake I missed (DEV.to)](https://dev.to/eon8games/i-shipped-my-solo-mobile-games-in-30-languages-and-app-store-review-caught-the-mojibake-i-missed-1dmh)
