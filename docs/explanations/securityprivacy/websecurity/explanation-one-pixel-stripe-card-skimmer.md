---
title: One-pixel image card skimmer targeting a Stripe checkout
diataxis: Explanation
domain: security-privacy
topic: web-security
source: HackerNews
source_url: https://twitter.com/Scott_Helme/status/2138230239595503641
date: '2026-12-31'
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# One-pixel image card skimmer targeting a Stripe checkout

Scott Helme's post describes a card skimmer hidden in an invisible **1px image**. According to the post, JavaScript runs through the image's `onload` handler, hides the real Stripe form, displays a fake form, and captures card details.

![Reported one-pixel card-skimmer chain](one-pixel-card-skimmer.svg)

## Why the attack can look successful

The reported chain then completes the payment through Stripe. The customer can receive the order while the attacker obtains the full card details, so a normal-looking confirmation is not evidence that the data remained inside the payment flow.

A reply in the same thread says the captured payment data was sent to a publicly readable webhook-testing endpoint on `requestcatcher.com`, with no login required. Treat that detail as a report from the thread, not as an independently reproduced observation.

## Security implications

The important failure is not image size; it is untrusted script execution in the checkout DOM. Relevant controls include a restrictive Content Security Policy, avoiding inline event-handler injection, DOM and third-party-script integrity checks, and monitoring for unexpected outbound destinations. A successful Stripe payment and a safe checkout are separate properties.

The source post does not assign a CVE or provide a complete payload. The note therefore records the reported attack chain without inventing reproduction details.

## References

- [Original post by Scott Helme on X](https://twitter.com/Scott_Helme/status/2138230239595503641)
