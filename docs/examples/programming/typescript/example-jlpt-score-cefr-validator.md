---
title: TypeScript JLPT sectional-cutoff and CEFR validator example
diataxis: Example
domain: programming
topic: typescript
source: DEV.to Tech News
source_url: https://dev.to/ze_yu/building-a-typescript-jlpt-sectional-cutoff-cefr-2025-japan-hsp-visa-points-calculator-2en4
date: '2026-12-31'
keywords:
- knowledge-base
- typescript
- programming
- examples
---
# TypeScript JLPT sectional-cutoff and CEFR validator example

The article models N1–N3 as three 60-point sections and N4–N5 as a 120-point Language Knowledge & Reading section plus a 60-point Listening section. A discriminated union prevents mixing those shapes.

```ts
export type JlptLevel = 'N1' | 'N2' | 'N3' | 'N4' | 'N5';
export type CefrBand = 'A1' | 'A2' | 'B1' | 'B2' | 'C1' | null;

export type JlptScoreInput =
  | { level: 'N1' | 'N2' | 'N3'; languageKnowledge: number; reading: number; listening: number }
  | { level: 'N4' | 'N5'; languageAndReading: number; listening: number };

const OVERALL_PASS_MARKS: Record<JlptLevel, number> = {
  N1: 100, N2: 90, N3: 95, N4: 90, N5: 80,
};

function mapCefrBand(level: JlptLevel, total: number): CefrBand {
  if (level === 'N1') return total >= 142 ? 'C1' : 'B2';
  if (level === 'N2') return total >= 112 ? 'B2' : 'B1';
  if (level === 'N3') return total >= 104 ? 'B1' : 'A2';
  if (level === 'N4') return 'A2';
  return 'A1';
}

export function evaluateJlpt(input: JlptScoreInput) {
  const failedSections: string[] = [];
  let totalScore: number;

  if (input.level === 'N1' || input.level === 'N2' || input.level === 'N3') {
    totalScore = input.languageKnowledge + input.reading + input.listening;
    if (input.languageKnowledge < 19) failedSections.push('Language Knowledge');
    if (input.reading < 19) failedSections.push('Reading');
    if (input.listening < 19) failedSections.push('Listening');
  } else {
    totalScore = input.languageAndReading + input.listening;
    if (input.languageAndReading < 38) failedSections.push('Language Knowledge & Reading');
    if (input.listening < 19) failedSections.push('Listening');
  }

  const passedOverall = totalScore >= OVERALL_PASS_MARKS[input.level];
  const passedAllSections = failedSections.length === 0;
  const passed = passedOverall && passedAllSections;
  return {
    totalScore,
    passedOverall,
    passedAllSections,
    passed,
    failedSections,
    cefr: passed ? mapCefrBand(input.level, totalScore) : null,
  };
}
```

## Edge cases

- N1 scores 48 + 46 + 18 = **112** fail because Listening is below 19, even though the overall mark is reached; CEFR is `null`.
- N1 scores 50 + 51 + 44 = **145** pass and map to **C1**.
- N2 scores 44 + 43 + 38 = **125** pass and map to **B2**.

The equivalent validator logic was smoke-tested with Node against these three cases; all three passed.

The article also encodes Japan HSP points, including N1 +15 and the reported non-stacking of N2 +10 with a Japanese-university graduation bonus. Additional web searches returned no results, so verify JLPT, CEFR, and immigration rules against current official sources before making visa or study decisions.

## Source check (2026-12-31)

The linked DEV.to article describes the TypeScript validator and presents the December 2025+ CEFR bands and Japan HSP point rules as its subject matter. Those rules are source-reported here, not independently verified against Japan Foundation or Immigration Services Agency guidance. The three examples are useful for testing the TypeScript logic, but CEFR and visa decisions should be checked against current official sources rather than treated as legal or immigration advice.

## References

- [Original article and full validator](https://dev.to/ze_yu/building-a-typescript-jlpt-sectional-cutoff-cefr-2025-japan-hsp-visa-points-calculator-2en4)
