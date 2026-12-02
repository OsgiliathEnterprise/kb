---
title: Catch Performance Regressions in CI with a Recorded Session (EmuLabZip)
diataxis: How-to Guide
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News
source_url: https://dev.to/luispeixoto/catch-performance-regressions-in-ci-with-a-recorded-session-3l3d
date: 2026-12-01
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- how-to
---
# Catch Performance Regressions in CI with a Recorded Session (EmuLabZip)

A passing UI test only proves the app didn't crash on that run. It says nothing about start time growing by a second, memory peaking 40% higher, or requests silently failing. By the time someone notices, the offending change is buried under a dozen commits.

**EmuLabZip** (MIT-licensed, [github.com/LuisPeixoto/EmuLabZip](https://github.com/LuisPeixoto/EmuLabZip)) records what happened on the device during any command and holds the run to written-down limits. This note walks through wiring it into a GitHub Actions job.

## How It Works

`emulabzip ci` wraps any command (usually a test run) in a **session**: it starts recording, runs the command with output passed through unchanged, then stops, writes the session file, and exits with the command's own exit code. A session holds:

- log
- CPU and memory samples
- network requests (with `--network`)
- crashes
- screenshots every N seconds (`--screens`)
- optionally screen video and touch events

It does not inject anything into the app under test.

## Step 1: Record a Run

```bash
emulabzip ci -o run.ezsession --app com.example.app -- ./gradlew connectedCheck
```

Inspect the session later:

```bash
emulabzip session show run.ezsession
emulabzip session show run.ezsession --markdown   # formatted for a PR comment
emulabzip session timeline run.ezsession
```

`--markdown` output is designed for pull request comments, and `emulabzip ci --summary report.md` writes it for you. In GitHub Actions, if the `GITHUB_STEP_SUMMARY` variable is set, the report is appended to it automatically — no extra steps needed.

Useful flags:

- `--fail-on-crash` — fail the run when the app crashed during execution, even if the wrapped command passed
- `--screens 10` — screenshot every 10 seconds
- `--summary report.md` — write a markdown summary file

## Step 2: Write the Limits Down (Budgets)

Put an `emulabzip.toml` in the project root:

```toml
[budget]
start_time_ms = 800        # median start time; requires [startup]
memory_peak_mb = 300
cpu_avg_percent = 40
janky_frames_percent = 5
failed_requests = 0
log_errors = 10
crashes = 0

[startup]                  # measures start time before the command runs
runs = 5
kind = "cold"

[baseline]
tolerance_percent = 10
```

After the run, limits are checked and listed under **Budgets** in the report. If one is broken the exit code is 1 — unless the wrapped command failed first, in which case its own exit code wins. Two safety properties worth noting:

- A key that does not exist is an **error**, so a typo cannot silently switch a limit off
- A limit that could not be measured counts as **broken** rather than passing silently

## Step 3: Compare Against the Last Good Run (Baselines)

A budget catches absolute problems; a baseline catches "worse than before":

```bash
emulabzip ci -o run.ezsession --app com.example.app \
  --baseline last-good.ezsession --fail-on-regression -- ./test.sh

emulabzip session compare last-good.ezsession run.ezsession
```

A number counts as worse when it grew by more than the tolerance (10% by default). The report lists each metric as better, worse, or the same. Without `--fail-on-regression`, regressions are only reported — a good way to start before making them blocking.

To keep the last-good session available in CI, store it as a cache or artifact of your default branch and download it before the run.

## Step 4: The GitHub Actions Job

```yaml
name: UI tests
on: [pull_request]

jobs:
  android:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 17 }
      - name: Install EmuLabZip
        run: cargo install --git https://github.com/LuisPeixoto/EmuLabZip emulabzip-cli
      - uses: reactivecircus/android-emulator-runner@v2
        with:
          api-level: 34
          arch: x86_64
          script: >
            emulabzip ci -o run.ezsession --app com.example.app --fail-on-crash --screens 10
            -- ./gradlew connectedCheck
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: session
          path: run.ezsession
```

Download the artifact and open it in the desktop app, or read it with `emulabzip session show`.

## Bonus Checks for the Same Job

Two more checks fit into the same job:

- `emulabzip a11y --fail-on error` — gates on accessibility violations
- `--fail-on-security warning` — audits the app's security and privacy after the command

## Practical Notes

- EmuLabZip supports Android emulators **and** iOS simulators in one tool; sessions work for both.
- The CLI is installed from source via `cargo install --git ...`; there is no package-manager release channel documented in the article.
- Start in report-only mode (no `--fail-on-regression`), let baselines accumulate, then flip on failure for budgets that are stable.

![EmuLabZip CI flow](howto-emulabzip-ci-performance-regressions-recorded-session.svg)

## References

- [Catch performance regressions in CI with a recorded session (Luis Peixoto, DEV.to)](https://dev.to/luispeixoto/catch-performance-regressions-in-ci-with-a-recorded-session-3l3d)
- [Portuguese version](https://dev.to/luispeixoto/pegue-regressoes-de-desempenho-no-ci-com-uma-sessao-gravada-57d8)
- [EmuLabZip source (MIT)](https://github.com/LuisPeixoto/EmuLabZip)
- [EmuLabZip CI documentation](https://emulabzip.luispeixoto.dev/docs/ci/)
- [Budgets and baselines docs](https://emulabzip.luispeixoto.dev/docs/budgets/)
