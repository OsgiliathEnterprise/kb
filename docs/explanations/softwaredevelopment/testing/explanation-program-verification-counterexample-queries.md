---
title: 'Program Verification: Negating the Postcondition to Search for Counterexamples'
diataxis: Explanation
domain: software-development
topic: testing
source: DEV.to Tech News
source_url: https://dev.to/dliting/foundations-of-program-verification-part-4-negating-the-claim-and-searching-for-counterexamples-2684
date: 2026-12-29
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# Program Verification: Negating the Postcondition to Search for Counterexamples

Verification tools usually ask whether a contract violation is possible. For a function with precondition **P**, implementation relation **R**, and postcondition **Q**, the proof goal is:

```text
∀x, y. (P ∧ R) ⇒ Q
```

To search for a counterexample, keep P and R unchanged and negate only Q:

```text
∃x, y. P ∧ R ∧ ¬Q
```

Negating the whole implication incorrectly would also negate the assumptions. The counterexample query must preserve the legal input and the actual implementation behavior while requiring the promised result to fail.

![Proof goal and counterexample query using the same constraints](program-verification-counterexample-constraints.svg)

## Worked 8-bit example

For `inc(x: u8)`:

```text
P: x < 255
R: y = (x + 1) mod 256
Q: y > x
```

With `x < 255`, addition cannot wrap, so `y = x + 1`. Requiring `y ≤ x` produces `x + 1 ≤ x`, which is unsatisfiable. Therefore no legal counterexample exists.

If the precondition is accidentally removed, `x = 255` gives `y = 0`, and `y ≤ x` holds. That is the single counterexample exposed by dropping P. A small Python enumeration makes the same point:

```python
def inc(x):
    return (x + 1) % 256

failures = [(x, inc(x)) for x in range(256) if inc(x) <= x]
print([(x, y) for x, y in failures if x < 255])  # []
print(failures)                                  # [(255, 0)]
```

## Reading solver answers

| Solver answer | Meaning for the counterexample query |
| --- | --- |
| `sat` | A concrete model satisfies P, R, and ¬Q; request the model to inspect the violating input and output. |
| `unsat` | No values satisfy P, R, and ¬Q; within the fidelity of the constraints, the contract holds. |
| `unknown` | The solver did not decide, often because of a timeout; it says nothing about contract correctness. |

An `unsat` result is only as strong as the constraints submitted to the solver. If P, R, or Q does not faithfully describe the program, the proof is not meaningful.

## Why contracts still matter after verification

A weak postcondition can make a later call appear invalid. After `y = inc(100)`, a contract that only promises `result > x` allows values from 101 through 255; a verifier may therefore warn that the next call could receive 255 even though this implementation always returns 101. Strengthening the postcondition to `result == x + 1`, after verifying that the implementation satisfies it, lets the verifier prove the next precondition.

This is the central trade-off: precise contracts improve compositional verification, but they require enough information to prove the desired properties.

## References

- [Original DEV.to article, Part 4](https://dev.to/dliting/foundations-of-program-verification-part-4-negating-the-claim-and-searching-for-counterexamples-2684)
- [Z3 guide: satisfiability and validity](https://microsoft.github.io/z3guide/programming/Z3%20Python/Introduction/#satisfiability-and-validity)
- [SMT-LIB standard](https://smt-lib.org/papers/smt-lib-reference-v2.7-r2025-04-09.pdf)
- [J. A. Robinson, A Machine-Oriented Logic Based on the Resolution Principle](https://web.stanford.edu/class/linguist289/robinson65.pdf)
