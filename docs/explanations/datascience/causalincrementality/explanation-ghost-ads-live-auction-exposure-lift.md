---
title: 'Ghost Ads in a Live Auction: Measuring Ad Exposure Lift, Not Eligibility Lift'
diataxis: Explanation
domain: data-science
topic: causal-incrementality
source: Netflix TechBlog
source_url: https://netflixtechblog.com/to-catch-an-uplift-measuring-the-impact-of-ads-on-netflix-b5f3e838b56d
date: 2026-12-08
keywords:
- knowledge-base
- causal-incrementality
- data-science
- explanations
---
# Ghost Ads in a Live Auction: Measuring Ad Exposure Lift, Not Eligibility Lift

Netflix's ads tier (250M+ monthly active viewers as of mid-2026) needs **incremental** impact of ads on brand awareness, purchase intent, and conversion. This note explains the ghost-ads framework Netflix uses to get a valid counterfactual for *exposure*, and why the naive alternatives fail.

## The Core Identification Problem

A standard split test compares treated vs. control members, but measures the wrong estimand:

- **Eligibility lift vs. exposure lift.** With limited ad slots and competing advertisers, many treated members never see the focal ad. If only 20% of treated members see the ad, the eligibility-based estimate is **5× too small** for what exposure-based pricing demands (advertisers pay per exposure).
- **Filtering the treatment group breaks comparability.** Comparing only treated members who *saw* the ad against the whole control group is biased: ad targeting correlates with the outcome (a hat ad targets hat-wearers, so the "exposed" subgroup differs systematically from the control group). This is a post-treatment selection bias — the filter applies only to one arm.

**The fix:** compare *exposed* treatment members with control members who **would have been exposed** had the experiment not withheld the ad. Finding that counterfactual group is the entire job of the ghost-ads infrastructure.

## Three Flavors of Ghost Ads

| Approach | Mechanism | Failure mode |
|---|---|---|
| **Placebo ads** | Serve control members an unrelated real ad (e.g. a charity PSA) | Introduces a contaminating exposure that can shift mood, behavior, or perception of surrounding ads; not the true counterfactual |
| **Ghost ads in a simulated auction** (original method, Johnson/Lewis/Nubbemeyer 2017) | Exclude the focal campaign from control auctions; run a parallel *simulated* auction including it | Measurement is only as good as the auction simulation; even well-calibrated simulations drift from reality |
| **Ghost ads in a live auction** (Netflix's choice) | Control members enter the **real** auction; targeting, ranking, and bid evaluation run identically; if the focal ad wins, it is withheld, the runner-up serves, and a *ghost impression* is logged | Heavier engineering lift; touches real delivery decisions, so it needs careful monitoring |

## Netflix's Implementation: Three Stages

1. **Randomization (at arrival, not precomputed).** The allocation service hashes `campaign_id + member_id` with **MurmurHash3** and maps the result to treatment or control. Benefits: new members can be allocated flexibly; no member is systematically stuck in one arm across different focal campaigns; assignment is stable for each (campaign, member) pair over time.
2. **Enforcement (one choke point).** Instead of modifying the auction pipeline in many places, all activity is concentrated in a single stage: *after bids are evaluated, before ads are served*. For each focal campaign, a dedicated targeting rule flags the campaign's control members; when the flag fires, the system removes the focal ad, falls back to the next-best bid, and serves as if the ad never existed.
3. **Logging.** A ghost impression is logged at the moment designed to mimic when real ad-serving logs record an impression. Ghost impressions accumulate for control in parallel with real impressions for treatment, producing two comparable member populations.

See [diagram: ghost-ads live auction flow](diagram-ghost-ads-live-auction-flow.svg).

## Quality Monitoring: SRM and Its Rolling Cousin

Experiment-level quality metrics must converge to ~0% as an experiment ramps, asserting two conditions: (1) the ghost mechanism actually blocks the focal ad from control, and (2) treatment and control look statistically similar (no **sample ratio mismatch**, SRM). Alerts fire when any metric leaves a tight range.

Beyond per-experiment metrics, **ecosystem monitoring** watches for auction-wide system changes: `rpSRM` (rolling podding SRM) tracks SRM over a rolling lookback window (e.g. a few hours) instead of the experiment lifetime. Its median across active experiments detects shared, high-frequency movements — evidence of an upstream change in the fast-moving auction ecosystem — so partner teams can be alerted before results become materially wrong.

## Building Measurement Products on the Counterfactual

### Brand Lift (survey outcomes, non-response bias)

In-product surveys ask ad tier members about ad recall, brand awareness, purchase consideration/intent, and favorability. New identification problem: **members who respond to the survey may not represent everyone who saw the ad**. Netflix reweights respondents with an **inverse propensity score model** producing a composite weight `w(x)` over:

- `T=1`: saw the ad
- `S=1`: was sent the survey
- `R=1`: responded to the survey
- `X=x`: covariates
- `A=1`: ad eligible (saw the ad, or would have seen it)

Comparing *weighted* responses between arms estimates lift for the whole ad-exposed population, not just survey responders.

### Conversion Lift (events on the advertiser's site)

Conversions happen off-platform, so advertisers share events via the **Netflix Conversions API (CAPI)** and **Netflix Pixel**; Netflix identity resolution matches them to profiles using advertiser-provided identifiers, reporting only in aggregate under strict privacy controls.

### Productization

- **Pre-flight planning:** learn from an advertiser's past experiments to shape future campaigns.
- **Mid-flight optimization:** definitive results need 2+ weeks, but early segment-level lift signals (after a few days) inform adjustments; creative-variation infrastructure is in progress.
- **Post-flight reporting:** peer-relative, spatially granular, explanatory context — with privacy guardrails preventing one partner from inferring another's performance.

## Why This Matters Beyond Netflix

Ghost ads are the general recipe for any platform-treatment experiment where **delivery is scarce or competitive** (ads, notifications, search boosts, feed placements): eligibility ITT estimands understate per-exposure effects by the exposure rate, and exposed-only comparisons are post-treatment biased. The live-auction variant trades simulation risk for engineering surface — and needs SRM-style monitoring as a first-class system requirement, not an afterthought.

## Try It (Mental Checklist for Your Own Platform)

1. Is your estimand eligibility or exposure? Report the ratio of treated actually exposed — it is your understatement factor.
2. Can you run control traffic through the *real* ranking/bidding stack and withhold at the last moment? If not, what does your simulation risk drifting into?
3. Where is your single enforcement choke point? Multiple touchpoints = multiple places for bugs to leak the focal treatment into control.
4. What converges to ~0% when your system works? Define cumulative SRM and a rolling SRM before launching the first experiment.

## References

- **Netflix TechBlog — To Catch an Uplift: Measuring the Impact of Ads on Netflix**: [https://netflixtechblog.com/to-catch-an-uplift-measuring-the-impact-of-ads-on-netflix-b5f3e838b56d](https://netflixtechblog.com/to-catch-an-uplift-measuring-the-impact-of-ads-on-netflix-b5f3e838b56d)
- **Johnson, Lewis & Nubbemeyer — Ghost Ads: Improving the Economics of Measuring Online Ad Effectiveness (Journal of Marketing Research, 2017)**: [https://journals.sagepub.com/doi/10.1509/jmr.15.0297](https://journals.sagepub.com/doi/10.1509/jmr.15.0297)
- **Eric Seufert — Measuring advertising incrementality using Ghost Ads (MDM)**: [https://mdm.co/measuring-advertising-incrementality-using-ghost-ads/](https://mdm.co/measuring-advertising-incrementality-using-ghost-ads/)
- Related notes: [[howto-randomize-ab-test-assignment-and-enforce-sutva]], [[explanation-potential-outcomes-and-unconfoundedness]], [[howto-target-customers-with-uplift-modeling]]
