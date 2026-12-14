---
title: 'Silent Partial Commits in Go: Unchecked bufio.Scanner Errors and the errors.As
  Named-Interface Trap (Gitaly Case Study)'
diataxis: Explanation
domain: programming
topic: go
source: DEV.to Tech News
source_url: https://dev.to/mspg1456/silent-partial-deletions-in-gitaly-fixing-an-unchecked-bufioscanner-and-a-go-interface-trap-3icd
date: 2026-12-14
keywords:
- knowledge-base
- go
- programming
- explanations
---
# Silent Partial Commits in Go: Unchecked bufio.Scanner Errors and the errors.As Named-Interface Trap (Gitaly Case Study)

A real production bug in GitLab's Gitaly (issue #7637, fix in MR !9777) that bundles two classic Go error-handling anti-patterns. The affected RPC, `CleanupService.ApplyBfgObjectMapStream`, consumes a streamed object map of `<old-oid> <new-oid>` lines and deletes internal refs (`refs/keep-around/`, `refs/merge-requests/`, `refs/environments/`, `refs/pipelines/`) that still point to rewritten commits after a `git filter-repo`/BFG history rewrite — otherwise leaked secrets or large blobs stay reachable and un-GC-able.

## Bug 1 — `Scan()` returning `false` is not `io.EOF`

Before the fix:

```go
scanner := bufio.NewScanner(reader)
for i := int64(0); scanner.Scan(); i++ {
    // parse oldOID, newOID, validate, call c.processEntry(...)
}
return updater.Commit() // committed whatever was queued so far — even on error!
```

`bufio.Scanner.Scan()` returns `false` both at clean EOF **and** on error (e.g. `bufio.ErrTooLong` for a line over `bufio.MaxScanTokenSize` = 64 KiB, or an `io.Reader` failure such as a mid-stream gRPC `Recv()` error). With no `scanner.Err()` check, Gitaly treated premature stop as EOF, called `updater.Commit()`, **committed partial ref deletions, and returned OK** — a half-cleaned repository with no signal to the operator.

The fix: check `scanner.Err()` before committing, and classify:

```go
if err := scanner.Err(); err != nil {
    if errors.Is(err, bufio.ErrTooLong) {
        return invalidObjectMapError{err: fmt.Errorf("scanning object map: %w", err)} // -> InvalidArgument
    }
    return fmt.Errorf("scanning object map: %w", err) // -> Internal
}
return updater.Commit()
```

Transactional safety comes from `updateref.Updater` (wraps a long-lived `git update-ref --stdin`): if `Commit()` is never called, `defer updater.Close()` tears the transaction down without writing anything.

## Bug 2 — `type errInvalidObjectMap error` is a named interface, not a distinct type

While writing the regression test for a mid-stream `Recv()` failure (expected gRPC `Internal`), the author got `InvalidArgument` instead. Root cause:

```go
type errInvalidObjectMap error // an INTERFACE whose method set == error's
...
var invalidErr errInvalidObjectMap
if errors.As(err, &invalidErr) {
    return structerr.NewInvalidArgument("%w", invalidErr)
}
return structerr.NewInternal("%w", err) // effectively DEAD CODE
```

`errors.As` checks *assignability to the target interface*. Every non-nil `error` implements `Error() string`, so `errors.As` matched **every** error — all internal failures were misclassified as client errors (`InvalidArgument`).

Fix — a concrete struct instead of a named interface:

```go
type invalidObjectMapError struct{ err error }
func (e invalidObjectMapError) Error() string { return e.err.Error() }
func (e invalidObjectMapError) Unwrap() error { return e.err }
```

Now `errors.As(err, &invalidErr)` succeeds only when that concrete type is in the unwrap chain.

## Regression-testing lessons

The MR adds tests for the over-long line (line of `bufio.MaxScanTokenSize+1` bytes → `InvalidArgument`, ref still present) and for mid-stream `Recv()` errors (fake stream server returning an error after one valid chunk → `Internal`, ref still present). Takeaways:

1. **Always check `scanner.Err()` after a `Scan()` loop that commits side effects.**
2. **Never define error types as `type myErr error`** — use concrete structs with `Error()`/`Unwrap()`.
3. **Assert both the error status AND the side-effect state in tests** — checking only `err != nil` would have missed the status-code bug; checking only the status without inspecting `gittest.GetReferences` would not have proved rollback.
4. Caveats the tests do *not* cover: they call the RPC directly with a fake server rather than over live gRPC; partial response entries can still be streamed to the client before the final error (notifier sends per-entry chunks inside the scan loop even though nothing is committed).

## References

- [Silent Partial Deletions in Gitaly — DEV.to](https://dev.to/mspg1456/silent-partial-deletions-in-gitaly-fixing-an-unchecked-bufioscanner-and-a-go-interface-trap-3icd)
- [Gitaly issue #7637](https://gitlab.com/gitlab-org/gitaly/-/work_items/7637)
- [Gitaly MR !9777](https://gitlab.com/gitlab-org/gitaly/-/merge_requests/9777)
- [Go bufio.Scanner docs](https://pkg.go.dev/bufio#Scanner), [Go errors.As docs](https://pkg.go.dev/errors#As)
- Related in KB: [explanation-go-bounding-concurrency-errgroup-leaks.md](explanation-go-bounding-concurrency-errgroup-leaks.md)
