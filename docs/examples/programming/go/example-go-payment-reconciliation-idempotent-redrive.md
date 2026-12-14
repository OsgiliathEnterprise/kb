---
title: 'Payment Reconciliation in Go: Business-Key Idempotency, Bounded Retries and
  Redrive Budgets'
diataxis: Example
domain: programming
topic: go
source: DEV.to Tech News
source_url: https://dev.to/seraphinalyn7139/go-payment-reconciliation-how-to-bound-redis-and-aws-sqs-retries-5amd
date: 2026-12-14
keywords:
- knowledge-base
- go
- programming
- examples
---
# Payment Reconciliation in Go: Business-Key Idempotency, Bounded Retries and Redrive Budgets

A payment provider can finish a request before the worker records its outcome. Retrying an *unresolved* task is reasonable; treating it as a **new financial operation** is dangerous. This note reproduces the article's runnable acceptance model (Go stdlib only, no network) that pins down the boundary: identity, lost-acknowledgment replay, bounded attempts, and a budgeted redrive.

> The code below is copied verbatim from the source article and was reviewed by hand; it was **not executed in this environment** (no Go toolchain on this host). Save as `main.go` and run `go run main.go` — each step asserts an invariant, and a violation panics instead of printing a misleading success.

## Design decisions before choosing a broker

- **Stable business key.** Identity = `provider | settlement date | statement ID` — a design choice for statement-level reconciliation, not a universal payment key. Revised statements need a correction policy distinguishing legitimate changes from accidental replay. Decide this boundary *before* selecting the queue, otherwise a functioning retry system keeps performing the wrong financial operation "with impressive efficiency".
- **Acceptance test defined first:** deliver the same business key twice — including once after a simulated lost acknowledgment — and require **exactly one committed result**. This is an application invariant, not a claim of exactly-once queue delivery.
- **Broker choice:** AWS SQS = buy built-in retry + DLQ infrastructure (fits a nightly close); Redis = build retry scheduling and failure management yourself (justified for smaller, real-time, low-latency workloads); RabbitMQ = dead-letter exchanges within an exchange-based design. In all three cases **the application still owns the meaning of "already reconciled"**.
- **SLO on completed reconciliation, not messages accepted.** The operational signal is unresolved work approaching the close deadline while retries consume worker capacity; raising concurrency without checking provider capacity enlarges the backlog. Recovery needs an **admission budget** plus a stop condition.

## The executable acceptance model

```go
package main

import (
	"fmt"
	"time"
)

type Job struct {
	Provider  string
	Day       string
	Statement string
}

type Outcome struct {
	Key       string
	Duplicate bool
}

type Ledger struct {
	committed map[string]Outcome
	writes    int
}

func key(j Job) string {
	return j.Provider + "|" + j.Day + "|" + j.Statement
}

func reconcile(l *Ledger, j Job, providerReady bool) (Outcome, error) {
	k := key(j)
	if result, exists := l.committed[k]; exists {
		result.Duplicate = true
		return result, nil
	}
	if !providerReady {
		return Outcome{}, fmt.Errorf("statement unavailable: %s", k)
	}
	result := Outcome{Key: k}
	l.committed[k] = result
	l.writes++
	return result, nil
}

func require(ok bool, message string) {
	if !ok {
		panic(message)
	}
}

func main() {
	ledger := &Ledger{committed: make(map[string]Outcome)}
	statement := Job{Provider: "provider-demo", Day: "2026-12-01", Statement: "statement-0042"}

	// Step 1: commit under a stable business identity.
	first, err := reconcile(ledger, statement, true)
	require(err == nil && !first.Duplicate, "first commit failed")

	// Step 2: lose the acknowledgment and deliver the same job again.
	second, err := reconcile(ledger, statement, true)
	require(err == nil && second.Duplicate, "duplicate was not recognized")
	require(ledger.writes == 1, "duplicate financial effect")
	fmt.Println("lost acknowledgment: one commit")

	// Step 3: bound attempts for an unavailable statement.
	blocked := Job{Provider: "provider-demo", Day: "2026-12-01", Statement: "statement-0043"}
	delays := []time.Duration{time.Second, 2 * time.Second, 4 * time.Second}
	var deadLetters []Job
	for attempt, delay := range delays {
		_, err = reconcile(ledger, blocked, false)
		require(err != nil, "unavailable statement unexpectedly committed")
		fmt.Printf("attempt %d failed; planned delay %s\n", attempt+1, delay)
	}
	deadLetters = append(deadLetters, blocked)
	require(ledger.writes == 1, "failed attempt changed ledger")

	// Step 4: admit a bounded redrive after correcting the cause.
	headroomPerSecond := 5
	recoveryWindowSeconds := 120
	batch := len(deadLetters)
	require(batch <= headroomPerSecond*recoveryWindowSeconds, "redrive exceeds recovery budget")
	for _, job := range deadLetters {
		_, err := reconcile(ledger, job, true)
		require(err == nil, "redrive failed")
	}
	require(ledger.writes == 2, "redrive did not commit once")
	fmt.Println("available statement: one additional commit")
}
```

## What the model deliberately does not do

- The `map` models committed results **inside one process** — a runnable acceptance model, not durable financial storage. For production, replace it with durable storage enforcing uniqueness at the chosen business boundary, and commit the reconciliation result and dedup record **atomically**. It is sequential by design; copying it into concurrent workers would not enforce the invariant.
- The delays are illustrative policy values (printed, not slept); the slice models quarantine locally, not a durable DLQ. Transport behavior belongs to an integration test.
- An **external financial side effect needs protection at its own boundary** — a local uniqueness check cannot undo a duplicate write already accepted by the provider. If a provider request's outcome is uncertain, preserve the business key and reconcile the provider's state before issuing another write.
- The delimiter-based key assumes identifiers cannot contain `|`; use an unambiguous encoding for unrestricted inputs.
- **Acknowledge after the durable decision:** if a retry finds a committed result, confirm it without repeating the effect.

## Broker comparison (ownership view)

| Option | Buy-vs-build boundary | Team still owns | Fit |
|---|---|---|---|
| Redis | Build retry scheduling + job-failure management | Custom DLQ, recovery admission, business idempotency | Smaller real-time workloads where low-latency retries justify the burden |
| AWS SQS | Buy retry + DLQ infrastructure | Business idempotency, worker capacity, redrive policy | Nightly close where managed failure infrastructure matches the roadmap |
| RabbitMQ | Dead-letter exchanges for DLQ routing | Broker operating model + financial-effect policy | Exchange-based designs with explicit DLQ routing |

## References

- [Go Payment Reconciliation: How to Bound Redis and AWS SQS Retries — DEV.to](https://dev.to/seraphinalyn7139/go-payment-reconciliation-how-to-bound-redis-and-aws-sqs-retries-5amd)
- Related in KB: [Idempotent webhook handlers in Node.js](../../../how-to/backendengineering/eventdrivenarchitecture/howto-idempotent-webhook-handlers-nodejs.md), [Bounding concurrency in Go](../../../explanations/programming/go/explanation-go-bounding-concurrency-errgroup-leaks.md)
