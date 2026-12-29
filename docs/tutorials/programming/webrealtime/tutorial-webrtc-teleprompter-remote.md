---
title: 'Tutorial: Build a Phone Remote for a Browser Teleprompter with WebRTC'
diataxis: Tutorial
domain: programming
topic: web-realtime
source: DEV.to Tech News
source_url: https://dev.to/jay_promptercue/building-a-teleprompter-remote-that-works-over-webrtc-400f
date: 2026-12-28
keywords:
- knowledge-base
- web-realtime
- programming
- tutorials
---
# Tutorial: Build a Phone Remote for a Browser Teleprompter with WebRTC

This walkthrough builds a low-latency phone controller for a browser teleprompter. WebSockets can relay every command through a server, but WebRTC keeps the control data path peer-to-peer; the server is needed only for signaling.

## 1. Create the signaling session

Use a small Node.js signaling server with `ws`. The laptop creates a session, receives a short random ID, and renders a QR code containing a URL such as `https://example.com/remote?id=abc123`. The phone joins that session.

The laptop is always the offerer and the phone the answerer, avoiding glare. Create the data channel on the laptop **before** generating the SDP offer so the channel is negotiated during the initial exchange. Exchange SDP offers/answers and ICE candidates through the signaling server.

## 2. Use a small, idempotent control protocol

Send JSON messages over the data channel:

```javascript
// Phone -> Laptop
{ type: "cmd", action: "scroll", value: 1 }
{ type: "cmd", action: "scroll", value: 0 }
{ type: "cmd", action: "speed", value: 1.5 }
{ type: "cmd", action: "mirror", value: true }
{ type: "cmd", action: "reset" }

// Laptop -> Phone
{ type: "state", scrolling: true, speed: 1.5, mirror: false, progress: 0.42 }
```

Set `ordered: true` and reliable retransmits for control commands. Duplicate `scroll: 1` messages should be harmless. Version the protocol in the handshake so older clients and new actions can be distinguished. See `webrtc-teleprompter-signaling.excalidraw` for the signaling and data-path split.

## 3. Normalize the scroll loop

Keep scroll position as a float and normalize time to a 60 fps baseline. Otherwise a 120 Hz display doubles the scroll speed.

```javascript
let position = 0;
let speed = 1;
let scrolling = false;
let lastTime = performance.now();

function tick(now) {
  const dt = (now - lastTime) / 16.67;
  lastTime = now;
  if (scrolling) {
    position += speed * dt;
    container.scrollTop = position;
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
```

Send state roughly every 100 ms while scrolling if the phone needs progress feedback; dropped state messages are recoverable because the next message corrects them.

## 4. Handle browser and network failures

- If STUN/ICE fails, show an error and offer HTTP polling as a slower fallback.
- On mobile browsers, require a user gesture before creating the peer connection.
- Add a ping/pong handshake after the data channel opens to detect a lost first message.
- Apply mirror transforms only to the script-text wrapper so controls and scrollbars are not flipped.

## References

- [Building a Teleprompter Remote That Works Over WebRTC](https://dev.to/jay_promptercue/building-a-teleprompter-remote-that-works-over-webrtc-400f)
