---
title: 'TinyRink: On-Device Table-Hockey Tracking and Live Commentary'
diataxis: Explanation
domain: ai-machine-learning
topic: computer-vision
source: HackerNews
source_url: https://simedw.com/2026/12/23/tinyrink-ice-hockey/
date: '2026-12-23'
keywords:
- knowledge-base
- computer-vision
- ai-machine-learning
- explanations
---
# TinyRink: On-Device Table-Hockey Tracking and Live Commentary

The TinyRink article describes a practical computer-vision pipeline for an iPhone app that tracks a table-hockey game, detects goals, and generates commentary. It is useful as an example of how a constrained environment can make an otherwise difficult tracking problem tractable.

## Pipeline and design decisions

1. **Capture and calibration.** An overhead phone camera records at 120 fps. The author drew the players' allowed tracks on a reference photo and used advertising logos as landmarks. OpenCV ORB features match those landmarks to calculate a homography; optical flow follows points between frames.
2. **Lighting correction.** Because the lighting changed during the day, the app samples RGB values in 12 regions known to be white ice and interpolates corrections between them.
3. **Player association.** Player position is constrained by the drawn tracks. Helmet and jersey colors provide cues, and all 12 players are matched together so that two neighboring rods cannot claim the same helmet.
4. **Puck tracking.** Dark, round candidates are scored by a tiny CNN with **4,761 parameters**. The input is a current color crop plus two older grayscale crops, each resized to **20 × 20 pixels**. A Kalman filter uses position and velocity to reject implausible jumps; the article reports that the weights and biases occupy about **19 kB**.
5. **Goal and score events.** A disappearing puck is ambiguous because it can also disappear into a save. The app waits about **0.4 seconds** for it to reappear and uses replay frames to correct mistakes.
6. **Commentary.** Audio is pre-generated rather than dependent on a network connection. The article used Gemini 3.8 Flash TTS for a limited set of events and applies timing rules: wait **320 ms** in corners and **120 ms** near the goal before commenting.

![Diagram 1 — explanation-tinyrink-on-device-tracking](explanation-tinyrink-on-device-tracking-excalidraw-1.svg)

## Reported evaluation

The author evaluated a 54-second recording with **67 manually marked puck frames**, counting a detection within **14 pixels** as a match. Teleports were counted as jumps greater than **90 pixels** across **6,422 frames**.

| Version | Puck found (67 frames) | Teleports (6,422 frames) |
| --- | ---: | ---: |
| Original dark-round heuristic | 49/67 | 68 |
| Kalman filter | 56/67 | 7 |
| Kalman filter + CNN | 63/67 | 1 |

The final version also gave up on about **14% of frames**. In a six-minute game, the phone recorded **42,996 frames** and examined the puck in **35,132** of them. These are project-specific results, not a general benchmark: much of the tuning used the same game.

## Commentary event rule

The article includes a shortened Swift rule that suppresses repetitive commentary:

```swift
let pause = event.urgent ? 2.25 : 3.25
let repeatAfter = event == .boards ? 12.0 : 6.0

guard time - lastCall >= pause,
      time - (history[event] ?? -.infinity) >= repeatAfter
else { return nil }

history[event] = time
lastCall = time
return playByPlay.next(event)
```

## Reuse and gaps

- Reusable patterns are homography-based calibration, track-constrained player association, Kalman smoothing plus a small classifier, and replay-assisted event correction.
- The article does not provide complete training, inference, or app code, so it is not a standalone reproducible tutorial.
- No existing KB note covered this tracking pipeline; the main gap is independent evaluation on a held-out rink and lighting conditions.

## References

- [Simon Edwardsson: I built a live commentator for my kids' table hockey game](https://simedw.com/2026/12/23/tinyrink-ice-hockey/) — original project write-up and reported measurements.
