---
title: 'ClickHouse ch-go Cancel Packet: Length versus Capacity in Go Buffers'
diataxis: Explanation
domain: programming
topic: go
source: DEV.to Tech News
source_url: https://dev.to/joshbarros/clickhousech-go-the-cancel-packet-that-started-with-00-2fe9
date: '2026-12-27'
keywords:
- knowledge-base
- go
- programming
- explanations
---
# ClickHouse ch-go Cancel Packet

A one-byte buffer initialization error changed a ClickHouse cancellation packet from `03` to `00 03`. The query was cancelled, but the server interpreted the leading zero as a Hello packet and recorded a protocol error instead of `QUERY_WAS_CANCELLED_BY_CLIENT`. The fix is tracked in [ClickHouse/ch-go PR #1239](https://github.com/ClickHouse/ch-go/pull/1239).

## Root cause

```go
buf := make([]byte, 1) // length=1, capacity=1; buf[0] == 0
ClientCodeCancel.Encode(buf) // appends 0x03 -> 00 03
```

`make([]byte, 1)` allocates a slice whose **length** is one and whose first element is zero. Encoding appends rather than overwrites that existing byte. The fix is to allocate length zero with capacity for one byte:

```go
buf := make([]byte, 0, 1) // length=0, capacity=1
ClientCodeCancel.Encode(buf) // appends 0x03 -> 03
```

For binary protocols, “allocate a buffer” and “allocate a buffer with length zero” are different operations.

## Verification

The pull request's `TestClientCancelQueryPacket` uses a recording `Dialer`, cancels `SELECT sleep(2)` against a real ClickHouse server, and asserts that the last write is exactly `[]byte{03}`. It fails before the fix with `00 03` and passes afterward.

The change also ran `go test ./...`, focused race tests, `go vet`, `gofmt`, and manual checks against ClickHouse 25.8, 26.9, and 26.10.

## Reusable debugging rule

For wire protocols, assert the **exact bytes written**, not only a higher-level “cancelled” result. A test that checks only the final application state can miss a malformed packet that the server happens to tolerate or misclassify.

## References

- [DEV.to article: the cancel packet that started with 00](https://dev.to/joshbarros/clickhousech-go-the-cancel-packet-that-started-with-00-2fe9)
- [Original engineering note](https://josuebarros.com/blog/clickhouse-ch-go-cancel-packet)
- [ClickHouse/ch-go PR #1239: cancellation fix](https://github.com/ClickHouse/ch-go/pull/1239)
- [ch-go repository and protocol references](https://github.com/ClickHouse/ch-go)
