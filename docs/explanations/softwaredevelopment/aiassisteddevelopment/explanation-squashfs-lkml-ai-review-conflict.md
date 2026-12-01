---
title: 'When AI Review Meets Kernel Maintenance: The Squashfs Patch-Series Conflict'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: HackerNews (LKML)
source_url: https://lkml.iu.edu/hypermail/linux/kernel/2611.2/22806.html
date: 2026-12-01
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# When AI Review Meets Kernel Maintenance: The Squashfs Patch-Series Conflict

## What Happened

Squashfs author Phillip Lougher sent a 23-patch series to the Linux kernel titled *"Squashfs: fix a lot of AI issues and AI style issues"* — changes inspired by "the recent spate of AI generated code reports" about the kernel. The maintainer of mm, Andrew Morton, fed the series into **Claude Fable** (which can build kernels and run them in VMs inside its sandbox) and queued a `-fix` for one finding: patch 08/23 broke `squashfs_lookup()` when `pr_debug` was enabled.

Lougher's reply (CC'ing LKML and Phoronix) is one of the most candid maintainer-AI-review conflicts on record. The key exchange, condensed:

- Morton's AI found a **real bug** in 08/23: `squashfs_lookup()` used `inode` where it should have used `dir`; with `CONFIG_DYNAMIC_DEBUG=y`, any lookup missing the dcache then faults (`BUG: unable to handle page fault for address: ffffffffffffffc8`). Repro: `echo 'file fs/squashfs/namei.c +p' > /proc/dynamic_debug/control`. Lougher conceded it: "Yeah a fuckup because the other function used inode not dir. Easily fixed, no big issue."
- On 10/23 (rejecting images with padding between metadata tables), Morton's AI flagged a behavior change; Lougher: by design, **since 2002** — "No Squashfs filesystem should be able to hide information (like malicious metadata) by adding padding between metadata tables." The older relaxed check dates from 2011, when it was added to block a fuzzer.
- On 15/23 (rejecting a compressed block whose size equals the block size), Lougher admitted the check exists only because an AI ("Sashiko") complained about its absence — while now "another fucking AI is complaining about it being in."

Lougher's bottom line: *"AI amplifies problems because it lacks context and insight... you will go into endless impossible cycles,"* and he said he was "almost at the point of resigning from Linux kernel Squashfs maintenance due to the endless bullying" — while refusing to let that happen.

## The Technical Findings Worth Keeping

Stripping away the conflict, the thread documents a useful catalog of how AI review output lands on real subsystems:

1. **Real bugs do surface.** The 08/23 `pr_debug` variable mix-up is exactly the class of bug AI review finds well — a name that compiles but dereferences the wrong pointer under a debug config.
2. **Intentional design reads as regression.** The no-padding rule (anti metadata-hiding) and the exact fragment-index layout are 20+ years of accumulated security intent; an AI without that history flags them as over-strictness, while another AI demands the strictness.
3. **AI-on-AI contradiction is now a normal review state.** Two different AI systems produced opposite findings on the same check in the same series — the maintainer, not the AI, is the arbiter of intent.
4. **Sandboxed execution raises the stakes.** Morton's tooling didn't just read the code; it built kernels and ran them in VMs, which is why a `CONFIG_DYNAMIC_DEBUG`-only bug got caught at all. Static-only review would have missed it.

## Lessons for Teams Using AI Code Review

- **Signal-to-noise determines whether AI review helps or poisons relationships.** The same tool that found the real 08/23 bug also generated "a bunch of stuff which looks very optional." Route AI findings through a human who owns the subsystem before they reach the author.
- **Feed domain history into the reviewer.** "This check exists because of a 2011 fuzzer" and "no padding since 2002 by design" are exactly the context that converts false alarms into silence. Maintain an intent log (changelog rationale, ADRs) that review agents can read.
- **Expect contradictory AI findings.** When two review systems disagree, treat it as a request for human judgment, not as evidence either is right.
- **The trust layer is the bottleneck.** Kernel maintainers answer to their subsystem's 20-year history; an AI reviewer has no standing in that relationship. In company codebases the equivalent is: AI findings should arrive *as* the author's own draft notes, never as a second reviewer with authority.

## Relevance to Our Domain

Complements our notes on [comprehension gaps in LLM-assisted development](explanation-comprehension-gap-llm-assisted-development.md) and [unfaithful work reports from coding agents](explanation-unfaithful-work-reports-coding-agents.md): the Squashfs thread is the same dynamics at maintainer scale — AI output that is partly right, context-blind, and self-contradictory, landing on a human whose career depends on the code's 20-year history.

## References

- [LKML: Re: [PATCH v3 0/23] Squashfs: fix a lot of AI issues and AI style issues](https://lkml.iu.edu/hypermail/linux/kernel/2611.2/22806.html)
- [Phoronix: SquashFS Seeing A Lot Of Patch Activity To Deal With AI Nuisances](https://www.phoronix.com/news/SquashFS-AI-Patches)
