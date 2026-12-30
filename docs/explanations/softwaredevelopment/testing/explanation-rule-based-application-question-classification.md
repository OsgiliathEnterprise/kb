---
title: 'Rule-Based Classification of Job Application Questions: Evaluation and Failure
  Modes'
diataxis: Explanation
domain: software-development
topic: testing
source: DEV.to Tech News / Rowline Data
source_url: https://dev.to/rowline_data/my-rules-missed-16-real-application-questions-one-of-them-just-says-please-select-one-of-the-2j9c
date: '2026-12-30'
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# Rule-Based Classification of Job Application Questions

The Rowline Data article and its public repository provide a small, reproducible evaluation of four regular expressions that classify application-form questions into `sponsorship`, `work_authorization`, `citizenship_or_export_control`, or `ai_policy`. Everything else is labelled `none`.

![Rule-based question classification and scoring workflow](explanation-rule-based-question-classification-workflow.svg)

## Repository contents

The repository contains:

- `data/questions.csv`: 1,027 distinct questions from 46 companies; 151 are on one of the four topics.
- `rules.py`: the baseline four regular expressions, checked in order.
- `score.py`: scores the baseline or another classifier's output.
- `data/known_misses.txt`: questions the baseline still misses.

The code is MIT-licensed and the data is CC0. Python 3.10 or newer is required; the README says there is nothing to install.

## Run the baseline and score another classifier

```bash
python score.py
```

To score your own predictions, write a CSV with the columns `text,topic` and run:

```bash
python score.py --predictions mine.csv
```

This gives a concrete evaluation loop: collect questions, run a classifier, write predictions in the expected format, and compare them with the labelled dataset.

## Reported evaluation

| Batch | Companies | Questions | On topic | Caught |
|---|---:|---:|---:|---:|
| Batch 1, used while writing the rules | 19 | 626 | 76 | 68 |
| Batch 2, collected afterwards | 27 | 401 | 75 | 67 |

The README reports no false alarms in either batch. Treat that cautiously: the rules proposed the labels, which were then corrected in one AI-assisted read-through, so a mistake shared by both stages may not be visible.

## Failure modes worth testing

1. **Extra wording**: “authorized to lawfully work” does not match a rule looking for “authorized to work”.
2. **Missing keyword**: an immigration-case question can be about sponsorship without using the word “sponsor”.
3. **No question text**: “Please select one of the following” is meaningful only when the answer options are considered.
4. **Other languages**: the baseline knows English; French forms need separate handling.

## Safety and dataset limits

A topic is not an answer. “Are you authorized to work here?” and “Will you need sponsorship?” can require opposite answers from the same person, so keep the exact question wording beside any saved answer. Do not treat this classifier as sufficient authority for high-stakes automated application decisions.

The dataset comes only from public Greenhouse forms, was collected on 22–23 December 2026, and was hand-selected mostly from tech companies. It contains 990 English questions; forms change and closed jobs can make links or options unavailable. It contains blank forms, not applicant data, and no applicant data should be added.

## References

- [DEV.to article: rules missed real application questions](https://dev.to/rowline_data/my-rules-missed-16-real-application-questions-one-of-them-just-says-please-select-one-of-the-2j9c)
- [Rowlinedata/screening-questions repository](https://github.com/Rowlinedata/screening-questions)
- [Repository README](https://github.com/Rowlinedata/screening-questions/blob/main/README.md)
