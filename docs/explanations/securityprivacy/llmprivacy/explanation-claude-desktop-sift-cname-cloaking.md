---
title: Claude Desktop Sift telemetry and CNAME cloaking
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: HackerNews
source_url: https://www.tomshardware.com/tech-industry/cyber-security/claude-desktop-sent-plaintext-chat-titles-to-third-party-tracker-sift-through-a-cloaked-subdomain-telemetry-included-hardware-details-timestamps-and-chat-urls-with-zero-exemptions-for-enterprise-customers
date: 2026-12-31
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Claude Desktop Sift telemetry and CNAME cloaking

This note summarizes a reported privacy incident; it is not an independent technical verification of Claude Desktop. The source article describes research by David Bellamy and a subsequent audit by Priyesh.

![Reported Claude Desktop to Sift data flow](claude-desktop-sift-cname-cloaking.svg)

## Reported data flow and fields

The article says Claude Desktop on macOS sent plaintext chat titles, chat URLs, timestamped activity, device fingerprints, and user account IDs to Sift, a third-party fraud-prevention service. Additional research reported the tracker in Claude Desktop on Windows as well, so the reported issue was not limited to macOS.

The routing used CNAME cloaking: a first-party-looking hostname can resolve through a CNAME record to infrastructure controlled by another party. This can make the visible hostname less informative about the actual recipient, but it does not change the fact that data is sent to that recipient.

Anthropic is reported to have stopped sharing chat titles with Sift after a recent Claude Desktop update. That remediation should be treated as a version-specific claim until independently checked.

## Enterprise and product scope

The article reports that enterprise customers were not exempt and that the tracker had a carveout for users with an `@anthropic.com` employee login. It also says the auditor did not find the tracker in Claude Code CLI, which does not prove that no other Claude product or version shares data.

Anthropic's subprocessor page lists Sift for fraud detection and says this applies to all products except Claude for Government. A subprocessor listing establishes a relationship, not by itself the exact fields or scope of every data transfer described in the incident.

## Why this is distinct from other Claude Desktop reports

Do not conflate this Sift telemetry report with the separate Umber Finch device-check incident. They involve different components and evidence. The related KB note [Check the Claude Desktop Umber Finch indicator](../../../how-to/securityprivacy/aiagentsecurity/howto-check-claude-umber-finch-indicator.md) is useful for incident-triage context, but its version-specific traces should not be reused as proof of the Sift flow.

## Operational interpretation

For a privacy audit, enumerate the desktop app's local caches and network destinations, distinguish first-party hostnames from their CNAME targets, and avoid sharing raw logs that contain chat titles, URLs, account identifiers, or device fingerprints. A vendor update that disables one field should be verified rather than assumed to remove every other telemetry field.

## References

- [Tom's Hardware: Claude Desktop sent plaintext chat titles to third-party tracker Sift through a cloaked subdomain](https://www.tomshardware.com/tech-industry/cyber-security/claude-desktop-sent-plaintext-chat-titles-to-third-party-tracker-sift-through-a-cloaked-subdomain-telemetry-included-hardware-details-timestamps-and-chat-urls-with-zero-exemptions-for-enterprise-customers)
- [David Bellamy: Claude Sift Beacon evidence](https://github.com/DavidBellamy/claude-sift-beacon-evidence)
- [Anthropic subprocessor list](https://trust.anthropic.com/subprocessors)
