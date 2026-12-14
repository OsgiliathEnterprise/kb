---
title: 'rails-formal: TLA+ Models That Found Real Rails Concurrency Bugs'
diataxis: Example
domain: developer-tools-practices
topic: verification-evaluation
source: HackerNews
source_url: https://github.com/rafaelfranca/rails-formal
date: 2026-12-14
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- examples
---
# rails-formal: TLA+ Models That Found Real Rails Concurrency Bugs

A working, productive example of applying TLA+/TLC formal modeling to a real production codebase, from Rails' maintainer rafaelfranca. The models found bugs that shipped in Rails releases; several fixes merged into rails/rails cite the models directly (e.g. the checkout-across-re-pin deadlock tests added in [rails/rails commit ae95ecc](https://github.com/rails/rails/commit/ae95eccaf9e711fbf0acee665eb80979778911bb) reference `Pool.tla` with `Repin`).

## The methodology (the transferable part)

The repo enforces a discipline that keeps formal models honest:

1. **A model describes a design, not the code.** Every model action lists the exact Ruby methods it stands for (e.g. `Lease` ↔ `ConnectionPool#lease_connection`/`#checkout`; `Reap` ↔ `#reap`: `steal!` under the monitor, then `reset!`/`checkin`).
2. **Findings must be confirmed on the real code.** Each model ships with a Ruby test that runs against Rails at the pinned commit — and for fixed bugs, fails on the *parent* of the fix commit (replay). A passing model alone "says nothing about Rails".
3. **Fixes are model constants:** `TRUE` = code as it is; `FALSE` in a `before_*` configuration replays the bug, so TLC reproduces the exact violation the PR fixed.
4. **One model step = one Ruby critical section** (`synchronize`), matching where threads can actually interleave.

## Running it

```sh
nix shell nixpkgs#tlaplus -c bin/check        # ~22 min on 12 cores (TLC reference)
TLC_BIN=manyan bin/check                       # ~3.5 min with the manyan checker
bin/trace <dir> <module> <config>              # print one trace, per-state diffs
```

Ruby tests run in place with Ruby 3.4 + a small gem list standing in for Rails' bundle, or inside a rails/rails checkout via `-I` load paths.

## Representative findings

- **`before_60249` — stranded waiter:** a checkout starts waiting just after a group operation's ensure counted zero waiting threads → it waits out `checkout_timeout` on a pool that has room. TLC violated `NoStrandedWaiter` in 15 states; fix merged as [rails/rails#60249](https://github.com/rails/rails/pull/60249) (start the wait inside the critical section that discovers it cannot connect; `flush` bulk-creates connections for waiters).
- **`before_58490` — ABBA deadlock across re-pin** ([rails/rails#58478](https://github.com/rails/rails/issues/58478)): `checkout` reads `@pinned_connection.lock` (connection A), another thread unpins A and pins B (new lock), the waiting thread then takes the pool monitor and `verify`s B — acquiring B's lock *after* the monitor, while B's own checkout takes B's lock *before* the monitor. Permanent deadlock in transactional system tests with an Action Cable worker, ~once a day in the reporter's suite. The model needed a `Repin` change (per-pin locks, thread mid-checkout at unpin) to see it; the suggested issue fix (compare only the connection) still deadlocks when the *same* connection is re-pinned — the shortest trace TLC finds.
- **`before_60257` / `before_60257_spins`:** `attempt_to_checkout_all_existing_connections` counted the pinned connection returned by every `checkout` → `disconnect` stole a connection another thread was using, or spun forever on the monitor.
- **Open findings on main** (e.g. `pinned_unpin_in_flight` violates `HolderOwns` in 12 states) — the models are still finding things.

Invariants worth stealing for any pool/lease model: `ExclusiveLease`, `HolderOwns`, `NoLeak`, `NoStrandedWaiter`, `CheckoutEnds` (temporal, with a fairness assumption), `NoLockCycle`, `DeadReclaimed` (temporal, assumes the reaper keeps running).

Plus a stress-test bridge: `pool_invariants_stress_test.rb` runs the model's actions randomly on the **real** pool with six threads and asserts the same invariants — it fails with `LeaseRecorded` when a past fix is reverted, matching TLC's `before_4992df6` verdict.

## When this pattern pays off

Stateful resource protocols (pools, leases, pins, locks, reapers) with low-cardinality state and rare interleaving-dependent failures — exactly where integration tests under-sample. The cost discipline: ~22 min full check is acceptable CI-ish feedback; manyan cuts it 6×; TLC stays the reference.

## References

- Repository and full model catalog: [rafaelfranca/rails-formal](https://github.com/rafaelfranca/rails-formal)
- Merged fix citing the model: [rails/rails#60249](https://github.com/rails/rails/pull/60249)
- User-reported deadlock reproduced by the model: [rails/rails#58478](https://github.com/rails/rails/issues/58478)
- Regression tests derived from `Pool.tla`: [commit ae95ecc](https://github.com/rails/rails/commit/ae95eccaf9e711fbf0acee665eb80979778911bb)
- Related note: howto-fuzztla-hardened-testing-tla-model-checkers (same folder)
