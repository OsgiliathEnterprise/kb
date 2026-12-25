---
title: Roc's sans-IO model and the platform boundary
diataxis: Explanation
domain: programming
topic: roc
source: HackerNews
source_url: https://arjunbajaj.com/roc-is-sans-io/
date: '2026-12-25'
keywords:
- knowledge-base
- roc
- programming
- explanations
---
# Roc's sans-IO model and the platform boundary

**Sans-IO** means core logic performs no I/O itself. Pure functions and state machines receive events and return a new state plus a description of the next effect; a caller or host performs the actual I/O. The same core can therefore run against a real host, an asynchronous host, or a simulated host in tests.

Roc enforces a related boundary at the language level:

- Roc's standard library has no ambient clock, socket, or file access.
- A function that causes an effect is marked with `!` in its name.
- A pure function cannot call an effectful function.
- A Roc **platform** supplies host functions for I/O, memory management, and crash/debug handlers. The host can be Rust, Zig, Go, C/C++, or another environment.

This is stronger than a convention that merely discourages I/O: the compiler and platform interface make the effect boundary explicit.

## A pure state machine

The article's crossing example keeps timers and input outside the state machine. Its transition function only computes the next phase:

```roc
step : Phase, Event -> Phase
step = |phase, event| match (phase, event) {
    (Green, Pressed) => Yellow
    (Yellow, Elapsed) => Red(Walk)
    (Red(Walk), Elapsed) => Red(DontWalk)
    (Red(DontWalk), Elapsed) => Green
    _ => phase
}
```

The `timer` function likewise returns `NoTimer` or `After(milliseconds)`; it does not sleep. A host-side `main!` can call `Sleep.millis!`, `Stdout.line!`, and `Stdin.line!`, then feed the resulting events back into the pure module. The article's `expect` examples test transitions without a clock, socket, or terminal.

```excalidraw
{
  "type": "drawing",
  "version": 2,
  "source": "https://github.com/excalidraw/excalidraw",
  "elements": [
    {"id": "core", "type": "rectangle", "x": 60, "y": 80, "width": 300, "height": 100, "strokeColor": "#1e1e1e", "backgroundColor": "#c4e0f2", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Roc pure core\nstate + events -> next state", "fontSize": 14, "fontFamily": 1}},
    {"id": "host", "type": "rectangle", "x": 560, "y": 80, "width": 300, "height": 100, "strokeColor": "#1e1e1e", "backgroundColor": "#f9e0a3", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Host platform\nclock, socket, stdout", "fontSize": 14, "fontFamily": 1}},
    {"id": "test", "type": "rectangle", "x": 310, "y": 280, "width": 300, "height": 100, "strokeColor": "#1e1e1e", "backgroundColor": "#cdeac0", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Simulated host\ndeterministic tests", "fontSize": 14, "fontFamily": 1}},
    {"id": "a1", "type": "arrow", "x": 360, "y": 130, "width": 200, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [200, 0]]},
    {"id": "a2", "type": "arrow", "x": 560, "y": 130, "width": -200, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [-200, 0]]},
    {"id": "a3", "type": "arrow", "x": 460, "y": 180, "width": 0, "height": 100, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [0, 100]]}
  ]
}
```

## Design consequences

- Keep protocol and business logic in pure modules; put sockets, clocks, randomness, and terminals at the edges.
- Make the host interface as narrow as possible so it can be mocked.
- Libraries such as the article's `http` example can remain strict sans-IO, while a client such as `roc-pg` can drive I/O only through functions supplied by the platform.
- The same separation supports deterministic simulation testing and embedded ports, although the article's microcontroller support is a personal fork and project in progress, not a finished upstream target.

## Related notes

- `explanation-roc-deflate-near-c-speed.md` — Roc performance and compiler behavior.

## References

- [Arjun Bajaj: Roc is sans-IO](https://arjunbajaj.com/roc-is-sans-io/)
- [Roc tutorial: platforms](https://www.roc-lang.org/tutorial/#platforms)
- [Roc language documentation](https://www.roc-lang.org/docs/stable/langref/)
- [roc http library](https://github.com/roc-lang/http)
- [roc-pg library](https://github.com/niclas-ahden/roc-pg)
