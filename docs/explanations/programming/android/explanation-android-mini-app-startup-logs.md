---
title: Why Android Startup Logs Repeat When Opening a Mini App
diataxis: Explanation
domain: programming
topic: android
source: ai_superapp (DEV.to; AI-generated)
source_url: https://dev.to/ai_superapp/why-android-startup-logs-repeat-when-you-open-a-mini-app-1o1d
date: '2026-12-29'
keywords:
- knowledge-base
- android
- programming
- explanations
---
# Why Android Startup Logs Repeat When Opening a Mini App

Two Logcat lines can say `Application.onCreate` ran because the host and Mini App use a multiprocess setup. Repeating the line does not, by itself, prove that an SDK initialized twice. In the FinClip sample, the Mini App process performs callback work before returning from `onCreate`, while the other path initializes the host SDK.

The article is AI-generated and explicitly reports that no Android device test was performed. The Android steps below are therefore a test plan, not observed device behavior.

## Diagram

![FinClip host and Mini App startup paths](explanation-android-mini-app-startup-logs.svg)

## 1. Follow the two sample paths

The sample README shows a process guard before host initialization:

```java
if (FinAppClient.INSTANCE.isFinAppProcess(this)) {
    return;
}
```

In `MopApplication.java`, the paths after `super.onCreate()` differ:

- At line 34, the sample checks for a Mini App process. If so, it installs a callback at line 37; that callback can supply extension APIs, including a login API taking the activity. The method returns at line 52.
- The other path builds the host configuration and reaches `FinAppClient.INSTANCE.init` at line 98. The callback registration is not on this path.

Installing a callback and invoking it are separate events. Counting extension requests does not tell you how often callback installation occurred.

The guard answers “Is this a FinClip Mini App process?” A sync service in its own process can also receive a “no” answer. Android components can be assigned to processes in the manifest, so identify the intended host process explicitly and check the build variant you ship rather than assuming its process name matches the package.

## 2. Add debug-only process probes

For a debug build on Android 9 or later, the article uses one shared application-class helper:

```java
private static final String LIFE = java.util.UUID.randomUUID().toString();

private static void mark(String op) {
    android.util.Log.d("StartupProbe",
        LIFE + " " + android.app.Application.getProcessName()
        + " " + android.os.Process.myPid() + " " + op);
}
```

`Application.getProcessName()` requires API 28, and `Process.myPid()` supplies the process ID to follow in Logcat. The token is created once when the class loads; successive calls in the same process using the same class loader get the same value. Keep the token because a process can exit and a later process can have the same name.

Place `mark("callback")` immediately before callback installation and `mark("sdk")` immediately before SDK initialization. Instrument other call sites for the same operations too. Keep probes out of release builds. These marks count **attempts**; capture an initialization outcome separately if success matters.

## 3. Run the device test plan

Start with the host alone. Open one Mini App, return to the host, and reopen it; record whether the Mini App process survived the round trip. Repeat after a deliberate cold start. Map process names to roles from the configuration independently of which operation you observed—calling every process that logged `sdk` the host would hide the mistake being investigated.

For this check, the host owns SDK initialization and the Mini App process owns callback installation. Each should be attempted at most once per process lifetime in the startup path under test. That is a test policy for these two call sites, not a universal rule for a library designed to run in every process.

## 4. Analyze synthetic traces

Save the following as `startup.mjs` and run `node startup.mjs`. Each synthetic row contains a shortened lifetime token, an independently assigned process role, and a call-site label.

```javascript
import assert from "node:assert/strict"

function check(rows) {
  const allowed = { sdk: "host", callback: "mini" }
  const seen = new Set()
  const findings = []
  for (const [life, role, op] of rows) {
    if (role !== allowed[op]) findings.push("wrong role")
    const key = JSON.stringify([life, op])
    if (seen.has(key)) findings.push("repeat")
    seen.add(key)
  }
  return findings
}

const h = ["h1", "host", "sdk"]
const m = ["m1", "mini", "callback"]
const leak = ["m1", "mini", "sdk"]
const cases = [
  ["split", [h, m], []],
  ["wrong process", [h, leak], ["wrong role"]],
  ["same process", [h, h], ["repeat"]],
  ["fresh host", [h, ["h2", "host", "sdk"]], []],
  ["third process", [h, ["s1", "sync", "sdk"]], ["wrong role"]],
  ["both", [h, leak, leak], ["wrong role", "wrong role", "repeat"]],
  ["missing callback", [h], []]
]

for (const [name, rows, expected] of cases) {
  const actual = check(rows)
  assert.deepEqual(actual, expected, name)
  console.log(name, actual.join(", ") || "no flag")
}
```

The article reports that all seven assertions passed on Node.js 24.24.0. These are synthetic input checks, not Android device tests. A process-local flag can allow SDK initialization in both processes because each process has its own flag. A fresh host lifetime needs its own initialization.

The `missing callback` case is important: deleting callback registration still produces “no flag.” This checker detects misplaced and repeated calls, but cannot detect an expected call that never happened. For a cold launch, independently confirm that the Mini App process started and require callback installation for that lifetime. On a warm return, look for the existing registration in the earlier capture before expecting another one.

## 5. Check provider-driven initialization

Android's `Application` lifecycle documentation excludes content providers from the usual startup ordering guarantee. AndroidX App Startup uses a provider to discover initializers, so a return inside `Application.onCreate` cannot undo earlier work.

Open the merged manifest for the affected variant. Check the provider's process, initializer metadata, and dependencies that can bring the initializer in; compare that path with the explicit call logged before disabling anything.

A regression check has two parts: show that the Mini App process never reaches the host SDK call, then open the Mini App and verify that its required extension is still available. An early return can pass the first check while breaking the second.

## References

- [DEV.to: Why Android Startup Logs Repeat When You Open a Mini App](https://dev.to/ai_superapp/why-android-startup-logs-repeat-when-you-open-a-mini-app-1o1d)
- [FinClip Android demo README](https://github.com/finogeeks/finclip-android-demo/blob/master/README.md)
- [MopApplication.java, lines 31–105](https://github.com/finogeeks/finclip-android-demo/blob/2ae719e03e731f1f5a836f75e8c98ed04a7374c8/app/src/main/java/com/finogeeks/mop/demo/MopApplication.java#L31-L105)
- [Android processes and threads](https://developer.android.com/guide/components/processes-and-threads)
- [Application.getProcessName()](https://developer.android.com/reference/android/app/Application#getProcessName())
- [Process.myPid()](https://developer.android.com/reference/android/os/Process#myPid())
- [Application lifecycle documentation](https://developer.android.com/reference/android/app/Application#onCreate())
- [AndroidX App Startup](https://developer.android.com/topic/libraries/app-startup)
- [Android merged manifests](https://developer.android.com/build/manage-manifests)
