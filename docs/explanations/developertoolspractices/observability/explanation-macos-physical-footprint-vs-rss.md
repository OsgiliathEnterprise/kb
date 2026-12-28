---
title: 'Why macOS RSS can understate memory pressure: physical footprint and panic
  reports'
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/hssolution/eight-godot-processes-34-gb-one-8-gb-mac-reading-a-kernel-panic-2acl
date: '2026-12-27'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Why macOS RSS can understate memory pressure: physical footprint and panic reports

A source case study describes eight Godot processes reporting 34 GB on an 8 GB Mac mini. The panic report contained a watchdog timeout and compressor/swap warnings. The article explicitly says the report does not prove that memory pressure caused the watchdog failure; that distinction matters when using panic logs for root-cause analysis.

## RSS is not the whole memory footprint

RSS can omit pages that are compressed or swapped. On macOS, the `top` MEM column and the `rusage_info_v0` structure expose `ri_phys_footprint`, a `uint64_t` property available on macOS 10.9 and later. Apple's documentation confirms the field's type and availability, but not the article's specific measurements.

The article's Python approach reads the field without starting a subprocess:

```python
import ctypes
import struct
import sys

lib = ctypes.CDLL("/usr/lib/libSystem.B.dylib")

def footprint(pid):
    buf = ctypes.create_string_buffer(96)  # struct rusage_info_v0
    if lib.proc_pid_rusage(pid, 0, buf) != 0:
        return None  # process gone or not readable
    return struct.unpack_from("=Q", buf.raw, 72)[0]  # ri_phys_footprint

mem = footprint(int(sys.argv[1]))
print("not readable" if mem is None else f"{mem / 2**30:.2f} GB")
```

This is macOS-specific code; it was not executed on the Linux research host.

![RSS versus physical footprint during memory pressure](macos-memory-footprint.svg)

## What a useful watchdog should do

The article proposes checking process identity before each signal, treating an unreadable measurement as unknown rather than zero, and sending the signal before attempting a log write. Its example thresholds—6 GB for one process and 10 GB for a group on an 8 GB machine—are explicitly untuned guesses, not recommended defaults.

For a production watchdog:

1. Measure both RSS and physical footprint, and record swap/compressor pressure when available.
2. Re-check PID start time, process name, and user ID immediately before `SIGTERM` or `SIGKILL` to avoid PID-reuse mistakes.
3. Exclude interactive editors from automatic termination unless a separate policy says otherwise.
4. Treat a watchdog timeout as a symptom to investigate, not proof of the underlying cause.

## References

- [Original DEV.to case study](https://dev.to/hssolution/eight-godot-processes-34-gb-one-8-gb-mac-reading-a-kernel-panic-2acl)
- [Apple Developer Documentation — `rusage_info_v0`](https://developer.apple.com/documentation/kernel/rusage_info_v0)
- [Apple Developer Documentation — `ri_phys_footprint`](https://developer.apple.com/documentation/kernel/rusage_info_v0/1577445-ri_phys_footprint)
