---
title: Review moved lines separately from behavior changes in agent refactors
diataxis: How-to Guide
domain: developer-tools-practices
topic: git-workflow
source: DEV.to Tech News
source_url: https://dev.to/bbt-ko/codexga-mandeun-diffreul-ribyuhaessneunde-wae-han-geulja-beogeureul-nohcilgga-gitgwa-osfoundry-hwamyeoneuro-weonineul-cujeoghae-bwassda-2ed9
date: '2026-12-27'
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- how-to
---
# Review moved lines separately from behavior changes in agent refactors

A refactor can split one file into several new files while changing a single operator. In the source example, `if late <= GRACE_MIN:` became `if late < GRACE_MIN:`. Tests passed because none covered the exact 15-minute boundary, and the new file's added lines made the behavioral change easy to miss in a ordinary red/green diff.

## Review procedure

1. Establish a clean baseline and inspect the changed-file inventory.
2. Separate pure moves from behavior changes into two commits when possible.
3. Add boundary tests before or alongside the refactor. The article's example is:

   ```python
   from datetime import timedelta

   assert late_fee(DUE, DUE + timedelta(minutes=15)) == 0
   ```

4. Use moved-line awareness to reduce noise, then inspect every remaining hunk for semantic changes.
5. Do not treat colored diff output as proof of safety; it is a review aid, not a test.

For normal review, the article recommends:

```bash
git diff --color-moved=zebra main split-desk
```

The official Git documentation defines the modes:

- `plain` highlights any added line that was removed elsewhere, but is not very useful for determining whether a block was moved without permutation.
- `zebra` detects blocks of moved text and alternates colors between blocks. Reordered lines can break block detection, so a permutation may still need manual review.
- `blocks` detects moved blocks without the alternating color distinction.

The article also sketches a `residue.py` helper that cancels identical added and removed lines before pairing near-identical lines:

```python
import collections

count = {
    wanted: collections.Counter(
        text for sign, _, text in lines if sign == wanted
    )
    for wanted in "+-"
}
moved = count["+"] & count["-"]
```

Here `lines` must be parsed diff records in the form `(sign, path, text)`; the sketch is not a complete parser. A practical invocation is:

```bash
git diff main split-desk | python3 -I residue.py
```

Use the helper's reduced output to focus review, but retain the boundary tests as the authoritative check.

![Moved-line review and boundary tests](git-moved-lines-review.svg)

## References

- [Original DEV.to case study (Korean) — Codex diff review and the one-character bug](https://dev.to/bbt-ko/codexga-mandeun-diffreul-ribyuhaessneunde-wae-han-geulja-beogeureul-nohcilgga-gitgwa-osfoundry-hwamyeoneuro-weonineul-cujeoghae-bwassda-2ed9)
- [Git documentation — `git diff` and `--color-moved` modes](https://git-scm.com/docs/git-diff)
