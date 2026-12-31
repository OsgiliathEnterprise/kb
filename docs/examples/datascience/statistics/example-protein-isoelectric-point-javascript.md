---
title: Compute a Protein Isoelectric Point in JavaScript
diataxis: Example
domain: data-science
topic: statistics
source: DEV.to Tech News
source_url: https://dev.to/aleksandarstarcevic/computing-a-proteins-isoelectric-point-in-40-lines-of-javascript-3kb5
date: 2026-12-31
keywords:
- knowledge-base
- statistics
- data-science
- examples
---
# Compute a Protein Isoelectric Point in JavaScript

The isoelectric point (pI) is the pH where a protein's net charge is zero. For each ionizable group, the Henderson–Hasselbalch equation gives its charge contribution. Summing those contributions produces a monotonically decreasing charge curve; bisection then finds the zero crossing.

```javascript
// Bjellqvist-style pKa set used by Biopython's IsoelectricPoint.
const PK_POS = { K: 10.0, R: 12.0, H: 5.98 };
const PK_NEG = { D: 4.05, E: 4.45, C: 9.0, Y: 10.0 };
const PK_NTERM = {
  A: 7.59, M: 7.0, S: 6.93, P: 8.36,
  T: 6.82, V: 7.44, E: 7.7
};
const PK_CTERM = { D: 4.55, E: 4.75 };

function chargedGroups(seq) {
  const s = seq.toUpperCase().replace(/[^A-Z]/g, "");
  const pos = [PK_NTERM[s[0]] ?? 7.5];
  const neg = [PK_CTERM[s[s.length - 1]] ?? 3.55];

  for (const aa of s) {
    if (aa in PK_POS) pos.push(PK_POS[aa]);
    if (aa in PK_NEG) neg.push(PK_NEG[aa]);
  }
  return { pos, neg };
}

function netCharge(groups, pH) {
  let q = 0;
  for (const pk of groups.pos) {
    q += 1 / (1 + 10 ** (pH - pk));
  }
  for (const pk of groups.neg) {
    q -= 1 / (1 + 10 ** (pk - pH));
  }
  return q;
}

function isoelectricPoint(seq, tol = 1e-4) {
  const groups = chargedGroups(seq);
  let lo = 0;
  let hi = 14;

  while (hi - lo > tol) {
    const mid = (lo + hi) / 2;
    if (netCharge(groups, mid) > 0) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}
```

## Validation and limitations

The source author reports agreement to two decimals with Biopython for human ubiquitin (6.56), mature hen egg-white lysozyme (9.32), and GFP (5.67) when using the same pKa set. The DEV.to article labels itself as AI-written, so these comparisons should be treated as source-reported rather than independently reproduced. Biopython's current API exposes `ProteinAnalysis.isoelectric_point()` and `charge_at_pH()` for cross-checks.

The result is not context-independent:

- Different pKa sets can shift pI substantially; the author reports ubiquitin moving from 6.56 to 7.54 with the EMBOSS set.
- Cysteines in disulfide bonds are not freely ionizable. Counting all eight lysozyme cysteines as ionizable gives 9.32; excluding them gives 10.46.
- Tags, signal peptides, and propeptides change the sequence being evaluated. A 20-residue His-tag plus thrombin site moved the author's GFP estimate from 5.67 to 6.17.
- Sequence-based pI is an estimate for buffer and chromatography planning, not a measurement of a folded protein's actual charge.

## References

- [DEV.to article — 40 lines of JavaScript for protein pI](https://dev.to/aleksandarstarcevic/computing-a-proteins-isoelectric-point-in-40-lines-of-javascript-3kb5)
- [Biopython IsoelectricPoint documentation](https://biopython.org/docs/latest/api/Bio.SeqUtils.ProtParam.html)
