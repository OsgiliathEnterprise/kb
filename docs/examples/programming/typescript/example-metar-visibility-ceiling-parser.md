---
title: Parse METAR Visibility and Cloud Ceiling Without Losing Meaning
diataxis: Example
domain: programming
topic: typescript
source: DEV.to Tech News
source_url: https://dev.to/aloftwatch/building-a-fractional-visibility-faa-part-107-metar-and-cloud-ceiling-parser-in-typescript-o4n
date: '2026-12-29'
keywords:
- knowledge-base
- typescript
- programming
- examples
---
# Parse METAR Visibility and Cloud Ceiling Without Losing Meaning

The source article implements a numeric-only parser as a starting point. It is not a complete METAR grammar. The example below is an original adaptation for a small, explicit subset of tokens; it does not claim to support meters, `ND`, or compound tokens such as `M1/4P6SM`.

## Supported subset

- `M1/4SM`: less than 1/4 statute mile.
- `1/2SM`: exactly 1/2 statute mile.
- `P6SM`: more than 6 statute miles.
- `10+SM`: more than 10 statute miles.
- Cloud ceiling: the lowest `BKN`, `OVC`, or `VV` layer.

Unsupported tokens return `null`. A production METAR parser needs a complete grammar, unit handling, and aviation-domain review rather than extending this example by guesswork.

## TypeScript example

```ts
type Comparator = "exact" | "less" | "greater";
type Visibility = {
  value: number;
  comparator: Comparator;
  unit: "SM";
  raw: string;
};

function parseVisibility(token: string): Visibility | null {
  const match = token.match(/^(M|P)?(\d+\/\d+|\d+)(SM|\+SM)$/);
  if (!match) return null;

  const [, prefix, amount, suffix] = match;
  const value = amount.includes("/")
    ? Number(amount.split("/")[0]) / Number(amount.split("/")[1])
    : Number(amount);
  const comparator: Comparator = suffix === "+SM" || prefix === "P"
    ? "greater"
    : prefix === "M"
      ? "less"
      : "exact";

  return { value, comparator, unit: "SM", raw: token };
}

type CloudLayer = {
  type: "FEW" | "SCT" | "BKN" | "OVC" | "VV";
  heightFt: number;
};

function lowestCeiling(layers: CloudLayer[]): CloudLayer | null {
  const candidates = layers.filter((layer) =>
    layer.type === "BKN" || layer.type === "OVC" || layer.type === "VV"
  );
  if (candidates.length === 0) return null;
  return candidates.reduce((lowest, layer) =>
    layer.heightFt < lowest.heightFt ? layer : lowest
  );
}

const cases = ["M1/4SM", "1/2SM", "P6SM", "10+SM", "M1/4P6SM", "1200m", "ND"];
for (const token of cases) {
  console.log(token, JSON.stringify(parseVisibility(token)));
}

console.log("ceiling", JSON.stringify(lowestCeiling([
  { type: "FEW", heightFt: 1000 },
  { type: "BKN", heightFt: 2500 },
  { type: "OVC", heightFt: 1800 },
  { type: "VV", heightFt: 2200 },
])));
```

The logic was executed with Node 22.22.3 using type stripping. The outputs are `0.25/less`, `0.5/exact`, `6/greater`, `10/greater`, then `null` for `M1/4P6SM`, `1200m`, and `ND`; the ceiling example selects `OVC` at 1800 ft. Keep `raw` in downstream records so a null or comparator-bearing result can be reviewed manually.

## References

- [DEV.to article and original numeric-only parser](https://dev.to/aloftwatch/building-a-fractional-visibility-faa-part-107-metar-and-cloud-ceiling-parser-in-typescript-o4n)
- [14 CFR §107.51: small-UAS visibility and cloud-distance requirements](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-B/section-107.51) — regulatory context, not a general METAR ceiling definition
- [NOAA Aviation Weather Center METAR data](https://aviationweather.gov/api/data/metar?ids=KJFK&format=json)
