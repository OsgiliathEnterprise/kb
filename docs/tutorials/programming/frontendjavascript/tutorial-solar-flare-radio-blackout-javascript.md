---
title: Calculate a solar-flare radio-blackout map in JavaScript
diataxis: Tutorial
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/logicencoder/how-to-calculate-a-solar-flare-radio-blackout-map-in-javascript-p
date: 2026-12-31
keywords:
- knowledge-base
- frontend-javascript
- programming
- tutorials
---
# Calculate a solar-flare radio-blackout map in JavaScript

This tutorial follows the source article's plain-JavaScript exercise: parse a NOAA flare class, estimate where the Sun is overhead, apply the D-region absorption formula, draw a world map on a canvas, and load live flare data. No library or API key is required.

## 1. Convert a flare class to X-ray flux

Flare classes use a letter for a power of ten and a number for the multiplier. The letter map below converts names such as `C8.8`, `M5`, and `X9.3` to watts per square metre.

```javascript
const LETTER = { A: 1e-8, B: 1e-7, C: 1e-6, M: 1e-5, X: 1e-4 };

function classToFlux(name) {
  const m = /^([ABCMX])(\d+(?:\.\d+)?)$/.exec(name.trim().toUpperCase());
  if (!m) throw new Error('Not a flare class: ' + name);
  return LETTER[m[1]] * Number(m[2]);
}
```

For example, `X9.3` becomes `0.00093` W/m². One letter higher means ten times stronger.

## 2. Find the subsolar point

The source uses the low-precision solar formula from the *Astronomical Almanac*. It computes the latitude and longitude where the Sun is directly overhead and includes the correction that makes "solar noon" differ from 12:00 by up to about a quarter of an hour.

```javascript
const RAD = Math.PI / 180;
const wrap = (d) => ((d % 360) + 540) % 360 - 180;

function subsolarPoint(date) {
  const d = date.getTime() / 86400000 + 2440587.5 - 2451545.0;
  const meanLon = 280.460 + 0.9856474 * d;
  const g = (357.528 + 0.9856003 * d) * RAD;
  const lon = (meanLon + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * RAD;
  const tilt = (23.439 - 0.0000004 * d) * RAD;
  const ra = Math.atan2(Math.cos(tilt) * Math.sin(lon), Math.cos(lon)) / RAD;
  const lat = Math.asin(Math.sin(tilt) * Math.sin(lon)) / RAD;
  const sidereal = 280.46062 + 360.98564737 * d;
  return { lat, lon: wrap(ra - sidereal) };
}
```

## 3. Calculate the Sun's cosine at a location

The cosine is 1 with the Sun overhead, 0 at sunrise or sunset, and negative at night.

```javascript
function sunCosine(lat, lon, sun) {
  return Math.sin(lat * RAD) * Math.sin(sun.lat * RAD)
    + Math.cos(lat * RAD) * Math.cos(sun.lat * RAD)
    * Math.cos((lon - sun.lon) * RAD);
}
```

## 4. Apply the D-region absorption estimate

The article's `blockedUpTo` function estimates the highest frequency that loses at least 1 dB on the signal's path. It returns 0 when the cosine is non-positive because the flare cannot reach that location's atmosphere at night.

```javascript
function blockedUpTo(flux, cosine) {
  if (cosine <= 0) return 0;
  const overhead = 10 * Math.log10(flux) + 65;
  return Math.max(0, overhead) * Math.pow(cosine, 0.75);
}
```

Practice with the strongest flare of September 2017. The source reports approximately:

```javascript
const flux = classToFlux('X9.3');
const sun = subsolarPoint(new Date('2017-09-06T12:02:00Z'));

console.log(sun);                 // approximately { lat: 6.26, lon: -0.93 }
console.log(blockedUpTo(flux, sunCosine(sun.lat, sun.lon, sun))); // 34.7 MHz
console.log(blockedUpTo(flux, sunCosine(18.2, -63.0, sun)));      // 19.9 MHz
console.log(blockedUpTo(flux, sunCosine(-33.9, 151.2, sun)));     // 0 MHz
```

## 5. Draw the map

Use a 360 × 180 canvas so each pixel represents one degree. Fill an `ImageData` buffer and place it over a world map in a plain latitude/longitude projection.

```javascript
function drawBlackout(canvas, flux, date) {
  canvas.width = 360;
  canvas.height = 180;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(360, 180);
  const sun = subsolarPoint(date);

  for (let y = 0; y < 180; y++) {
    for (let x = 0; x < 360; x++) {
      const mhz = blockedUpTo(
        flux,
        sunCosine(89.5 - y, x - 179.5, sun)
      );
      const i = (y * 360 + x) * 4;
      img.data[i] = 255;
      img.data[i + 1] = 157;
      img.data[i + 2] = 69;
      img.data[i + 3] = Math.min(1, mhz / 35) * 220;
    }
  }
  ctx.putImageData(img, 0, 0);
}
```

## 6. Load live NOAA data

NOAA publishes the last seven days of flares as JSON and allows browser requests. Check the response status, ignore entries without `max_class`, and reduce the list to the strongest flare.

```javascript
const FEED = 'https://services.swpc.noaa.gov/json/goes/primary/xray-flares-7-day.json';

async function strongestThisWeek() {
  const res = await fetch(FEED);
  if (!res.ok) throw new Error('NOAA answered ' + res.status);
  const flares = (await res.json()).filter((f) => f.max_class);
  if (!flares.length) return null;
  return flares.reduce((a, b) =>
    classToFlux(b.max_class) > classToFlux(a.max_class) ? b : a
  );
}

async function showStrongest(canvas) {
  const flare = await strongestThisWeek();
  if (!flare) return;
  drawBlackout(canvas, classToFlux(flare.max_class), new Date(flare.max_time));
}
```

## Limitations to keep visible

- The formula is an estimate at the flare peak, not a full time-series forecast.
- "Blocked" means weakened by at least 1 dB; a signal at the edge can still get through.
- This model covers X-rays only. A later solar storm can disturb radio near the poles through a different mechanism.
- Mobile phones and Wi-Fi use higher frequencies and short paths, so this HF blackout estimate does not imply that they will fail.

## References

- [DEV.to: How to Calculate a Solar Flare Radio Blackout Map in JavaScript](https://dev.to/logicencoder/how-to-calculate-a-solar-flare-radio-blackout-map-in-javascript-p)
- [NOAA: Global D-region absorption prediction documentation](https://www.spaceweather.gov/content/global-d-region-absorption-prediction-documentation)
