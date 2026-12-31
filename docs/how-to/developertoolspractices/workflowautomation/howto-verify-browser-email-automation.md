---
title: Verify browser-driven email automation by reading the Sent folder
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/autarchai/my-email-automation-said-it-sent-nine-of-ten-never-left-7n9
date: '2026-12-31'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Verify browser-driven email automation by reading the Sent folder

Browser UI automation can return success while the message was never sent. In the article's incident, a reused compose window collected nine recipients into one draft, and the Send click actually saved the draft.

## Verification procedure

1. Send **one email at a time**.
2. Before entering data, check that the To field is empty; require exactly one recipient chip and a non-empty subject.
3. Click Send, then **reload the Sent folder** and find the intended recipient there. The destination read-back is the article's authoritative check that the webmail accepted the message; it does not by itself prove recipient inbox delivery.
4. If a batch goes wrong, preserve any needed evidence, then delete the artifact and confirm that the Drafts count decreased.

The article reports that four of the first attempts looked successful but only one was real. A returned script value, a closed compose window, or the absence of a visible error only establishes local or UI state. The guards—empty To field, one recipient chip, and non-empty subject—catch malformed drafts, not failed delivery. For other UI automation, use the cheapest read-back that observes the actual destination state; distinguish sent-folder confirmation from proof of inbox delivery when delivery matters.

## References

- [Original article: My email automation said it sent. Nine of ten never left.](https://dev.to/autarchai/my-email-automation-said-it-sent-nine-of-ten-never-left-7n9)
