---
title: 'The JavaScript Runtime as Five Pieces: Call Stack, Web APIs, Task Queue, Microtask
  Queue, Event Loop'
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/elite_dev/understanding-the-javascript-runtime-call-stack-event-loop-and-queues-4n7k
date: 2026-12-13
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# The JavaScript Runtime as Five Pieces

JavaScript executes code on a **single main call stack** — unlike Python, which can spawn OS threads via `threading` or separate processes. Because synchronous execution happens one frame at a time on the main thread, the runtime coordinates non-blocking work through five collaborating pieces:

1. **Call Stack** — function calls are pushed and run immediately. Running slow work (network, timers) directly here blocks everything: on a web page, a blocked main thread means a frozen UI.
2. **Web APIs** — timers, DOM events, and `fetch` are provided by the **browser environment**, not the JS engine. When you trigger `setTimeout` or a network call, the browser tracks that work outside the call stack so synchronous code keeps moving.
3. **Task Queue (macrotask/callback queue)** — when a Web API operation is ready to hand off its callback, the callback is *not* pushed straight onto the stack (that would interrupt running code). Callbacks from `setTimeout` and DOM event listeners wait here in **FIFO** order.
4. **Microtask Queue** — Promise handlers (`.then()`, `.catch()`, `.finally()`) and the resumption points after `await` in an `async` function live here. **Higher priority than macrotasks**: whenever the call stack clears, the runtime drains the *entire* microtask queue before pulling the next task-queue item.
5. **Event Loop** — the traffic coordinator. After a synchronous task finishes and the stack is empty: (a) push microtasks onto the stack until the microtask queue is empty, (b) then push the *next single* task-queue item, (c) repeat.

```js
setTimeout(() => console.log("Task Executed"), 3000);
```

## The `setTimeout` misconception: the delay is a minimum, not a schedule

The `3000` in `setTimeout(cb, 3000)` is the **minimum delay before the timer finishes and the callback becomes eligible to enter the task queue** — not the time it runs. If the call stack is still busy with synchronous code, or microtasks keep re-queuing themselves, the callback fires *after* 3 seconds, never "on the dot". A microtask that schedules another microtask starves the task queue indefinitely, because step (a) of the event loop must fully drain microtasks before step (b).

Practical ordering rule that falls out of this model:

```js
console.log("A");                                   // stack: runs now
setTimeout(() => console.log("B"), 0);              // task queue: next tick
Promise.resolve().then(() => console.log("C"));     // microtask: before B
console.log("D");                                   // stack: runs now
// Output: A, D, C, B
```

Even a `setTimeout(…, 0)` loses to any pending microtask — the classic interview ordering follows directly from the drain-before-pull priority, not from timer values.

## Why the model matters

- Explains observed async ordering (why `.then` beats `setTimeout`, why `await` resumes before the next macrotask).
- Explains how to avoid freezing the UI: keep synchronous stack work short; push long work to Web APIs (fetch, workers) instead of blocking the main thread.
- Explains microtask starvation: a self-rescheduling microtask loop can starve timers and DOM events, since the event loop never advances to the task queue while microtasks remain.

## References

- [Understanding the JavaScript Runtime: Call Stack, Event Loop, and Queues — DEV.to](https://dev.to/elite_dev/understanding-the-javascript-runtime-call-stack-event-loop-and-queues-4n7k)
- [Concurrency model and the event loop — MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Execution_model)
- [Tasks and microtasks — HTML specification](https://html.spec.whatwg.org/multipage/webappapis.html#microtask-queue)
