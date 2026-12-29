---
title: 'Weekly Challenge Examples: String Abbreviations and Equal Scores'
diataxis: Example
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/simongreennet/weekly-challenge-any-short-string-22d7
date: 2026-12-28
keywords:
- knowledge-base
- python
- programming
- examples
---
# Weekly Challenge Examples: String Abbreviations and Equal Scores

This note preserves two small Python examples from the source article and adds executable checks. They are examples, not a general string-processing library.

Source check (2026-12-28): the article identifies **Weekly Challenge 406**. Task 1 is **Abbreviation Magic**; Task 2 is **Equal Score**, which requires a split into two non-empty substrings with equal alphabet-position sums (`a = 1` through `z = 26`). The source's additional abbreviation examples are `perl → p2l` and `challenge → c7e`.

## Abbreviation

For strings longer than two characters, the abbreviation is the first character, the length minus two, and the last character:

```python
def abbreviation_magic(input_string: str) -> str:
    return (
        input_string[0] + str(len(input_string) - 2) + input_string[-1]
        if len(input_string) > 2
        else input_string
    )


assert abbreviation_magic("dig") == "d1g"
assert abbreviation_magic("internationalization") == "i18n"
assert abbreviation_magic("weekly") == "w4y"
assert abbreviation_magic("perl") == "p2l"
assert abbreviation_magic("challenge") == "c7e"
assert abbreviation_magic("is") == "is"
```

The input contract is lowercase English letters; the compact function also returns an empty string unchanged.

## Equal score

A character's score is its alphabet position (`a = 1` through `z = 26`). The function checks every split into two non-empty parts:

```python
import re


def equal_score(input_string: str) -> bool:
    if not re.search(r"^[a-z]+$", input_string):
        raise ValueError("String must contain lower case letters only")

    numbers = [ord(letter) - ord("a") + 1 for letter in input_string]

    return any(
        sum(numbers[:idx]) == sum(numbers[idx:])
        for idx in range(1, len(numbers))
    )


assert equal_score("aa") is True
assert equal_score("az") is False
assert equal_score("fcba") is True
assert equal_score("aaaa") is True
assert equal_score("abed") is False
```

The straightforward implementation uses slicing and summing at every split, so it is O(n²) in the worst case. A prefix-sum version would make the same decision in O(n), but that optimization is not needed for the challenge's short inputs.

Worked check: for `fcba`, the scores are `6, 3, 2, 1`. Splitting after `f` gives `6` on both sides (`f` versus `cba`), so the function returns `True`. This example makes the non-empty split requirement explicit and agrees with the assertion above.

## References

- [Weekly Challenge: Any short string (DEV.to, original article)](https://dev.to/simongreennet/weekly-challenge-any-short-string-22d7)
- [The Weekly Challenge](https://theweeklychallenge.org/)
