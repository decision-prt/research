---
issue: 1
title: "Why we record AI investment decisions before the outcome is known"
published: 2026-12-02
status: PUBLISHED
---

# Why we record AI investment decisions before the outcome is known

Every trading day, five widely used AI models get the same frozen market snapshot and make a paper-trading decision on each of 32 US stocks: buy now, commit to buy in four days, or stay in cash. Each decision, with its probabilities, reasoning and the alternatives it rejected, is sealed before the trade would be entered. Weeks later, the market scores it.

We call each record a **Print**. This newsletter is where we'll share what the Prints show.

## Why bother sealing decisions?

Backtests can't tell you how an AI would have decided *without knowing what happened next*. Models have read the history. A sealed, forward record can't be contaminated that way, and it can't be quietly edited later.

## What we found in our first week？

Our first research note started with a surprise. On the same snapshots, **GPT-6.1 Sol bought 20% of the time and GPT-6.2 Sol 1%**.

- More reasoning effort didn't change it.
- A stated risk preference didn't change it.
- Given fully specified bets, 6.2 took them almost every time.
- Given identical probabilities, 6.1 bought 11 times out of 59; 6.2 bought zero out of 55.

The lesson for anyone building agents: **models that look similar on forecasts can act very differently.** Test decisions, not just predictions, before you switch versions.

As a result, our panel now runs GPT-6.1 Sol in its OpenAI slot. GPT-6.2 Sol keeps running alongside as an *observed* model, outside our consensus numbers, so we can keep watching it.

Full write-up, data and code: [decisionprint.com/research/001](https://decisionprint.com/research/001)

## What you'll get each week？

- How each model bets: buy rates, position sizes, how often they hit the 25% cap
- Where the models agree and disagree, stock by stock
- How stable they are when asked the same question twice
- One decision from two models, side by side
- From early January, the first matured results

## What you won't get？

The Market calls or "best AI investor" rankings. Telling skill from luck takes far more matured decisions than we have. We'll say when we get there.

Paper trading only. Nothing here is investment advice.

## Corrections

2026-12-07: corrected a typo in the title ("know" → "known") and replaced "sealed before the market opens" with "sealed before the trade would be entered"; our commitment is to seal before the trade is entered, not before the open.
