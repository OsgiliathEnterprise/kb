---
title: Remove Clicks from Web Audio Test Tones with Gain Ramps
diataxis: How-to Guide
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News
source_url: https://dev.to/fix_myspeaker_ae36cdb0fa/fading-test-tones-in-and-out-removing-the-click-in-the-web-audio-api-3nog
date: '2026-12-30'
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- how-to
---
# Remove Clicks from Web Audio Test Tones with Gain Ramps

Starting an oscillator at full gain or stopping it abruptly can produce a click because the waveform jumps discontinuously. A short gain ramp at each end avoids that jump and keeps a speaker test from being confused with the rattle being diagnosed.

## Procedure

1. Create an `AudioContext` from a user click and call `resume()`; browsers keep it suspended until user interaction.
2. Create an oscillator and a gain node, then connect oscillator → gain → destination.
3. Schedule gain at zero at the start time, ramp to the desired level over the fade-in, hold the level, then ramp to zero at the end.
4. Start the oscillator and stop it at the scheduled end. Stop any previous oscillator before starting another.

```js
function playTone(ctx, { freq = 440, seconds = 1, level = 0.2, fade = 0.02 } = {}) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  const start = ctx.currentTime;
  const end = start + seconds;

  osc.frequency.value = freq;
  gain.gain.setValueAtTime(0, start);
  gain.gain.linearRampToValueAtTime(level, start + fade);
  gain.gain.setValueAtTime(level, end - fade);
  gain.gain.linearRampToValueAtTime(0, end);

  osc.connect(gain).connect(ctx.destination);
  osc.start(start);
  osc.stop(end);
  return osc;
}

button.addEventListener('click', async () => {
  const ctx = new AudioContext();
  await ctx.resume();
  playTone(ctx, { freq: 220, seconds: 1.5 });
});
```

The second `setValueAtTime(level, end - fade)` matters. `linearRampToValueAtTime` starts from the previous scheduled event; without this hold event, the ramp-down would begin immediately after fade-in and the tone would decay for its entire length.

## Choose the fade duration

Twenty milliseconds is a reasonable starting point. Very low tones need longer because one 50 Hz cycle already lasts 20 ms. A frequency-derived starting point is:

```js
const fadeFor = (freq) => Math.max(0.02, 2 / freq);
console.log(fadeFor(440), fadeFor(50)); // 0.02 0.04
```

Use a low default gain, and check browser compatibility: MDN marks `linearRampToValueAtTime()` as limited availability rather than Baseline.

Related existing note: [Zero-Login Multilingual Web Apps](../../../explanations/developertoolspractices/browserinternals/explanation-zero-login-multilingual-web-architecture.md), which also uses browser-synthesized audio.

The JavaScript is source-based and was not executed during this KB run.

## References

- [DEV.to article: Fading Test Tones In and Out](https://dev.to/fix_myspeaker_ae36cdb0fa/fading-test-tones-in-and-out-removing-the-click-in-the-web-audio-api-3nog)
- [MDN: `AudioParam.linearRampToValueAtTime()`](https://developer.mozilla.org/en-US/docs/Web/API/AudioParam/linearRampToValueAtTime)
