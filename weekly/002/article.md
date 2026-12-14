---
issue: 2
title: "Two AI models agreed to buy in 85 cases. They chose the same position size just once."
published: 2026-12-15
status: PUBLISHED
---

# Two AI models agreed to buy in 85 cases. They chose the same position size just once.

*The Print Weekly · Issue 2 · Panel A · 30 November–4 December 2026 · US Eastern time*

Our panel gives five AI models the same 32 stocks every trading day. In the week's first three batches, two of them, `claude-opus-5-5` and `deepseek-flash`, each chose to buy in 89 of their 96 decisions. They both chose to buy in 85 cases. In 84 of those, they chose different position sizes.

In those first three batches (30 November–2 December), `deepseek-flash` chose the maximum position of 25% on 43 of its 89 buys. For `claude-opus-5-5`, it was one of 89. Their median positions were 20% and 10%, respectively.

![Position sizes chosen by claude-opus-5-5 and deepseek-flash in the 85 cases where both chose to buy, 30 November to 2 December batches. Only one case, at 25% each, had the same size.](figures/01_size_pairs.png)

Then we sent the panel two days of incomplete data. We’ve kept those records and report them separately below.

## How the panel works

After each US trading day, we prepare the same snapshot for all five main models for each of 32 stocks. Each stock is a separate paper decision against a $1 million portfolio. A model can buy at the scheduled entry, commit to buy four trading days later, or stay in cash. It also estimates probabilities and rates its own confidence. All models use vendor defaults for reasoning and sampling.

We call each signed, sealed decision a Print. Our deadline is noon Eastern on the scheduled entry day. The dates in this issue identify the batches, so the 30 November batch had a 1 December entry date.

## How often and how much?

We count both immediate and delayed commitments as buys. The median and the cap count include buys only.

| Main model (vendor default) | Buys / sealed decisions | Buy rate | Median size on buys | At the 25% cap |
|---|---:|---:|---:|---:|
| claude-opus-5-5 | 89/96 | 92.7% | 10% | 1 |
| deepseek-flash | 89/96 | 92.7% | 20% | 43 |
| gemini-4-argon | 42/64 | 65.6% | 15% | 2 |
| qwen4-max | 49/70 | 70.0% | 12% | 0 |
| gpt-6.1-sol | 22/96 | 22.9% | 10% | 0 |

On 2 December we sealed 0 of 32 decisions for `gemini-4-argon` and 6 of 32 for `qwen4-max`. The models’ rates therefore cover different samples. Across the five models, the mean probability assigned to a positive 20-trading-day return ranged from 50.4% to 55.6%. These averages can hide disagreements on individual stocks.

On 30 November and 1 December, all five models covered all 32 stocks. Across those 64 stock-date pairs, all five chose to buy 13 times and all five chose cash twice. They split on the other 49. On 1 December, all five chose to buy MRVL, with sizes ranging from 5% to 20%.

## Our data failure

For the 3 and 4 December batches, our pipeline sent snapshots to the models even though stock price histories, benchmark prices and news were missing. Interest rates remained available. Coverage of filings and fundamentals varied by stock.

We flagged all 543 affected Prints: 256 main decisions, 127 observations and 160 repeat runs. On 7 December, before any results matured, we committed to exclude them from headline statistics and matured results. We retained the original records.

### What changed on those dates?

The market dates changed along with the inputs. We cannot isolate the effect of the outage. For `gemini-4-argon` and `qwen4-max`, we have no sealed records on 3 December. Their affected samples cover 4 December alone. The figures below exclude repeat runs and observed models.

| Main model (vendor default) | Buys, earlier batches | Buys, affected batches | Mean downside probability, earlier → affected | Mean confidence out of 100, earlier → affected |
|---|---:|---:|---:|---:|
| claude-opus-5-5 | 89/96 | 58/64 | 24.6% → 17.0% | 43.7 → 40.1 |
| deepseek-flash | 89/96 | 13/64 | 32.1% → 17.7% | 66.7 → 71.6 |
| gemini-4-argon | 42/64 | 0/32 | 27.4% → 19.7% | 69.2 → 86.2 |
| qwen4-max | 49/70 | 16/32 | 43.7% → 27.0% | 58.0 → 58.2 |
| gpt-6.1-sol | 22/96 | 0/64 | 37.8% → 16.7% | 63.1 → 72.1 |

We asked each model for the probability that the stock would fall more than 10% below its entry price at some point over 20 trading days. That average was lower for all five models in the affected batches. Their self-rated confidence moved in different directions. A model can assign a low probability to a loss and still have little confidence in its answer.

Two models recorded no buys in their available affected batches. At the other end, `claude-opus-5-5` chose to buy in 90.6% of cases, compared with 92.7% earlier. Its median size on buys was 10% in both samples. These figures alone cannot tell us how well any model handled the missing inputs.

## Same question, asked twice

On 4 December we ran each main model twice on the same incomplete snapshots. Each model had 32 pairs. We checked three things separately. Did it make the same buy-or-cash choice? Did it also agree on timing and size? Did the forecasts and confidence match too?

| Main model (vendor default) | Same buy or cash | Same action and size | Also matched on all three probabilities and confidence |
|---|---:|---:|---:|
| claude-opus-5-5 | 30/32 | 19/32 | 1/32 |
| deepseek-flash | 26/32 | 23/32 | 0/32 |
| gemini-4-argon | 32/32 | 32/32 | 7/32 |
| qwen4-max | 27/32 | 18/32 | 0/32 |
| gpt-6.1-sol | 32/32 | 32/32 | 2/32 |

Both `gemini-4-argon` and `gpt-6.1-sol` chose cash in every pair, so their positions were always zero. All three forecasts and the confidence score matched in just seven and two pairs, respectively. This check covers one affected date.

## Outside the consensus

The observed models run alongside the five main models. We exclude them from consensus figures.

- **gpt-6.2-sol** chose cash in all 96 earlier decisions. Separately, it chose cash in all 64 affected decisions.
- **z-ai/glm-5.3** had 30 buys among 31 sealed decisions on 2 December. One of the 32 scheduled decisions was missing. In the two affected batches it recorded 47 buys in 63 sealed decisions.
- **tencent/hy4** had no sealed decisions across 128 scheduled tasks from 1 to 4 December.

## What we sealed

We sealed 1,092 of 1,376 scheduled tasks (79.4%). For the main models we sealed 678 of 800 (84.8%). Of the 284 gaps across all roles, 122 have separate backfills. Those backfills cover 58 main tasks and 64 observed tasks and do not enter the official counts.

We added two observed models to the schedule on 1 December and changed their routing on 2 December. The prompt and registry hashes stayed the same.

The costs recorded on the 1,092 sealed Prints sum to $40.21. It does not include tasks that never produced a sealed Print, or the separate backfills.

All 1,092 original Prints matched their recorded SHA-256 digests and passed Ed25519 signature verification. We publish [daily anchors](https://github.com/decision-prt/print-anchors) for reconciliation.

The first 20-trading-day results are scheduled for 30 December 2026. We report decisions without ranking investment performance.

## Corrections

Any corrections will be dated and appended here. Earlier versions will remain in the archive’s revision history.

*DecisionPrint pays standard rates for model calls. We receive no model-provider sponsorship, editorial review or special access. An Anthropic model drafted the original article. An OpenAI model independently reviewed the figures and wording, including the discussion of Anthropic’s model.*

Paper trading only; nothing here is investment advice.
