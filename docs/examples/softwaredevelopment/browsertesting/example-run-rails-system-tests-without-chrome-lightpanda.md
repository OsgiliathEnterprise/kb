---
title: 'Example: Running Rails System Tests Without Chrome via the Lightpanda Capybara
  Driver'
diataxis: Example
domain: software-development
topic: browser-testing
source: DEV.to Tech News
source_url: https://dev.to/navidemad/i-ran-the-system-tests-of-10-open-source-apps-without-chrome-heres-what-broke-21ao
date: 2026-12-01
keywords:
- knowledge-base
- browser-testing
- software-development
- examples
---
# Example: Running Rails System Tests Without Chrome via the Lightpanda Capybara Driver

## The Demonstration
A Chrome worker in CI costs about **280 MB** of memory before the app has rendered anything; on a small CI runner, memory — not CPU — decides how many parallel workers you can run. This example demonstrates replacing Chrome with [Lightpanda](https://github.com/lightpanda-io/browser) (a headless browser written in Zig on V8, built for automation: it runs JavaScript and lays out the page but has no full rendering engine) through the [`capybara-lightpanda`](https://github.com/navidemad/capybara-lightpanda) driver, using the author's own evidence run: **706 of 712 examples pass across the system specs of ten open-source apps** — and documents exactly what the six failures are.

## Setup (working code)
Add the gem:

```ruby
# Gemfile
gem "capybara-lightpanda", group: :test
```

Pick the driver from an env var so your current one stays the default:

```ruby
# Minitest: in test/application_system_test_case.rb
# RSpec:    in your before(:each, type: :system) block
lightpanda = ENV["BROWSER"] == "lightpanda"
driven_by lightpanda ? :lightpanda : :selenium_chrome_headless
```

The driver talks CDP to Lightpanda instead of Chrome and downloads the browser version it was tested against — nothing to install, no chromedriver version-matching. Run a diagnostic pass:

```bash
bundle exec capybara-lightpanda report
# Lightpanda ran 12 examples: 11 passed, 1 failed (3.2 s, boot included).
# Failures by error:
#   1 × Minitest::Assertion
```

The report counts only examples that opened a page with Lightpanda and prints a pre-filled GitHub issue link (counts, error classes, versions — no test names, paths or page content; nothing is sent automatically).

## The Evidence: Ten Real Apps at Pinned Commits
The gem's CI patches ten open-source apps to run their own specs on the driver; the patches double as migration examples from Selenium, Cuprite and Playwright. One honesty rule: every known failure has a written cause in `causes.yml`, and a failure matching no recorded cause fails the job.

| App | Was on | Examples | Failing |
| --- | --- | --- | --- |
| Forem | Cuprite | 228 | 0 |
| Solidus | Selenium | 338 | 1 |
| Spree | Selenium | 40 | 0 |
| Decidim | Selenium | 32 | 0 |
| Campfire | Selenium | 27 | 1 |
| good_job | Cuprite | 25 | 4 |
| Mastodon | Playwright | 11 | 0 |
| alonetone | Playwright | 5 | 0 |
| TryRuby | Cuprite | 4 | 0 |
| Alchemy CMS | Selenium | 2 | 0 |

## The Six Failures, Four Causes
- **good_job ×2 — coordinate mouse + pointer capture.** Chart range selection is driven with Cuprite's screen-coordinate `mouse` API; the chart calls `setPointerCapture` on drag start. The gem has no coordinate mouse and Lightpanda lacks pointer capture (upstream issue #4568).
- **good_job ×2 — specs that check rendering.** One compares rendered offsets of table columns, one computes text contrast from resolved colors. Both need a browser that paints. They also exposed two real gaps: `getComputedStyle` returning default colors for a stylesheet rule (#4852) and a zero `flex-basis` being ignored (#4853).
- **Solidus ×1 — alert acceptance order.** The spec uses Selenium's `switch_to.alert` after the dialog opens; Lightpanda works the other way round (you give the answer before the action that opens the dialog). Capybara's own `accept_alert { … }` block does exactly that, so the fix is in the spec — this one fails by design, with a clear error.
- **Campfire ×1 — lost draft across rooms.** While a module dependency is still loading, Lightpanda holds back a timer that registers the editor's custom element, so restored text lands on a plain property instead of the editor. Reproduced outside Campfire: lost 10/10 on Lightpanda, restored 6/6 on Chrome (#4856).

As of writing, ten pull requests were open upstream for these gaps.

## Measured Numbers (Rails 8.1 app, Turbo + Stimulus, 24 system tests, laptop)
| Driver | Tests | Time | Memory per worker |
| --- | --- | --- | --- |
| Lightpanda | 24/24 | 6.89 s | ~17 MB |
| Chrome | 24/24 | 7.09 s | ~280 MB |

Speed is a wash — Capybara's own waits set the pace. Memory is the win, and with it the number of parallel workers the same machine can fit (a parallelism story the laptop numbers don't capture).

## What Stays on Chrome
- Visual regression (pixel comparison)
- Menus that only CSS `:hover` opens
- A second browser tab

Most suites keep those few specs on Chrome behind the same env var and move the rest. The driver also tracks Turbo's own activity — after each click it waits for the Turbo visit, frame load or stream render to finish — which removes one common cause of flaky specs (no measured flake rate quoted yet; that needs beta reports).

## Notes on Reliability
The gem is in public beta; the author answers beta issues within 48 h and explicitly wants more suites run through `bundle exec capybara-lightpanda report` — a clean run is as useful as a bug. Treat "706/712 across ten apps" as evidence of current coverage, not a guarantee for your app's edges.

## References
- [I ran the system tests of 10 open-source apps without Chrome. Here's what broke. (DEV.to)](https://dev.to/navidemad/i-ran-the-system-tests-of-10-open-source-apps-without-chrome-heres-what-broke-21ao)
- [capybara-lightpanda repository](https://github.com/navidemad/capybara-lightpanda)
- [capybara-lightpanda on RubyGems (v0.19.x, public beta)](https://rubygems.org/gems/capybara-lightpanda)
- [Lightpanda browser](https://github.com/lightpanda-io/browser)
