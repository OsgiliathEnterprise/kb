---
title: 'Two Testing Pitfalls in Layered Systems: Over-Mocking and Snapshot Sprawl'
diataxis: Explanation
domain: software-development
topic: testing
source: DEV.to Tech News
source_url: https://dev.to/neuralnair/two-testing-pitfalls-in-layered-systems-over-mocking-and-snapshot-sprawl-1nab
date: 2026-12-02
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# Two Testing Pitfalls in Layered Systems: Over-Mocking and Snapshot Sprawl

Symptom that signals both problems at once: rename a private helper and fifteen tests across three folders turn red — the behaviour hasn't moved an inch. Each cleanup then costs an afternoon of test repair, so the team quietly stops tidying. **Tests that punish improvement do more harm than having none**, and layered code makes two kinds of brittle tests easy to write.

## Pitfall 1: over-mocking (mocking inside a layer)

Stubbing a dependency *two layers down* — scripting the exact SQL query a database driver receives and asserting it ran once — means the test now knows how persistence works down to the SQL. Swap the storage library and every tool-level test fails, although nothing about pricing changed.

**Remedy: mock at the seam between layers, never within one.** Each layer already exposes a defined interface to the layer beneath it; that interface is the natural seam. A tool test should meet its dependencies at their interface and stay out of the machinery behind it.

Refinement from general practice: prefer a **small in-memory fake** over a scripted mock. A fake behaves like a real implementation, so tests assert on *outcomes* instead of on the call conversation — and they survive internal refactoring:

```ts
const drivers = (...pool: Driver[]): DriverRepo => ({
  nearest: async (zone) => pool.find((d) => d.zone === zone) ?? null,
});

it("applies surge pricing when no driver is nearby", async () => {
  const quote = await quoteRide({ drivers: drivers(), zone: "north" });
  expect(quote.surge).toBe(true); // what the caller gets, not which calls were made
});
```

## Pitfall 2: snapshot sprawl in the most volatile layer

The UI layer has the highest change rate of anything you own — exactly the worst place for a test whose only rule is "the rendered output must not differ from last time." The decay is predictable: a PR arrives with four hundred changed snapshot lines; reviewers can't spot the one meaningful change among the noise, so they approve; developers learn to regenerate and commit snapshots without reading the diff. At that point the test cannot fail for a good reason and protects nothing.

**Remedy: replace blanket snapshots with a few assertions about what a user depends on:**

- the control exists and has an accessible role and name;
- the message a person needs to read is visible;
- the one value that matters on this screen is shown.

Snapshots still earn their place on **small outputs whose changes mean something**: a serialised error payload, a formatted receipt, a short config object. A diff you can read in one glance is a useful test; a diff nobody scrolls through is noise. Same logic for visual-regression tooling: spend it on stable components, where a pixel change is news.

## The litmus question that catches both

Both traps tie a test to what the code *looks like* instead of what the layer *promises*. Before committing a test, ask:

> **If I rewrote the inside of this layer and kept its behaviour, would this test still pass?**

If no, the test is measuring the implementation. Layers make the question easy to answer because every layer has a stated contract. The takeaway: mock at the seam between layers, prefer fakes that behave over mocks that narrate, keep snapshots for output small enough to read — a test should break when behaviour changes and at no other time.

## References

- [Two Testing Pitfalls in Layered Systems: Over-Mocking and Snapshot Sprawl (DEV.to / neuralnair.com)](https://dev.to/neuralnair/two-testing-pitfalls-in-layered-systems-over-mocking-and-snapshot-sprawl-1nab)
- [The LVD testing pyramid (author's site)](https://neuralnair.com/lvd/articles/the-lvd-testing-pyramid)
