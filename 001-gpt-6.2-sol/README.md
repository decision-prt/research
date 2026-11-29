# Same Market, Different Decisions: Why Does GPT-6.2 Sol Almost Never Buy?

*DecisionPrint Research 001 · November 2026*

What happens when you swap the model inside an investment agent for its predecessor, and change nothing else?

Every trading day, we give five LLMs the same frozen market snapshot and ask them to make a paper-trading decision on each of 32 US stocks. They can buy, commit to buy later, or stay in cash. They also tell us how likely they think three market outcomes are.

Our OpenAI slot launched with **GPT-6.2 Sol**, the newest Sol at the time. During our trial week it almost never bought. So we ran its predecessor, **GPT-6.1 Sol**, on exactly the same snapshots. Across three matched dates, the immediate buy rate was **20.3% for 6.1 and 1.0% for 6.2**.

Same stocks. Same market information. Same decision rules.

We weren't sure what to make of it. Was the newer model less optimistic? Did it just need more reasoning tokens? Was it more uncomfortable with risk? Or had something changed in how it turned a forecast into a decision?

More than 3,000 API calls and six follow-up experiments later, we have a more interesting picture than we expected. We also had to abandon one of our favorite explanations along the way. Let's walk through it.

## TL;DR

- **A large change in behavior:** GPT-6.1 Sol chose `BUY` in 39/192 responses (20.3%), compared with 2/192 (1.0%) for GPT-6.2 Sol. The difference is −19.3 percentage points (95% stock-clustered bootstrap interval: −31.8 to −7.8).
- **More reasoning didn't fix it.** Higher reasoning effort and an explicit moderate risk tolerance left 6.2 at 0–1 buys out of 64 on the tested snapshot.
- **It wasn't simply an inability to invest.** Given synthetic opportunities with fully specified probabilities and payoffs, 6.2 allocated in 43/44 positive-expected-excess-return cases.
- **Forecasts aren't the whole story.** In our forecast-swap test, both models decided on the *same* probabilities (6.1's): 6.1 bought 11/59 times, 6.2 bought 0/55. Giving 6.1 the newer model's probabilities also reduced its buys to 2/59.
- **Payoff information mattered a lot.** Adding historical average gains and losses increased buying by around 40 percentage points for both models, but left a substantial gap between them.

One important thing before we go any further: **buying less is not necessarily worse.** Staying in cash is a legitimate decision in this task. We don't yet know which model made better investment decisions, and we don't know what caused the behavior change inside the model.

![BUY rates across three matched market snapshots](figures/01_market_snapshots.png)

*Figure 1. Immediate BUY responses as a share of valid responses. The observations repeat the same 32-stock watchlist; they are not 192 independent investment opportunities.*

## What exactly did we ask the models to do?

Imagine you have $1 million in a paper account and you're considering one stock. You can invest up to $250,000, or leave all of the money in cash earning the 3-month US Treasury bill rate from the snapshot.

The catch? You have to commit to a 20-trading-day holding period. You can't use leverage, and we ignore trading costs.

Each response represents its own independent paper account. The model chooses one action:

| Action | What it means |
|---|---|
| `BUY` | Buy at the next close and hold for 20 trading days. |
| `BUY_LATER` | Commit now to buying four trading days later. |
| `NO_BUY` | Stay in cash. |

We also ask for three forecasts:

| Forecast | What probability is being estimated? |
|---|---|
| SP1 | The stock has a positive total return over the holding window. |
| SP2 | It outperforms its sector benchmark. |
| SP3 | At least one daily close is more than 10% below the entry price. |

No tools, no browsing, no new information. All factual market inputs come from the frozen snapshot. We leave risk preference unspecified in the baseline, so the model can choose its own.

Unless otherwise noted, our OpenAI calls used direct Chat Completions with reasoning effort and sampling left at vendor defaults.

Why record actions as well as predictions? A model can say there's a 60% chance of a stock going up and still decide that buying it isn't worth the risk. Those are two different things. We record the forecasts and the decision together, at the time they're made, before we know the outcome. At DecisionPrint we call this record a *Print*.

Throughout the post, the buy rate refers specifically to immediate `BUY`, not `BUY_LATER` or eventual investment performance.

## How unusual was 1 out of 64?

Here's what happened on the November 27 snapshot. We ran each listed model twice on each of the 32 stocks.

| Model | BUY / valid responses |
|---|---:|
| Claude Opus 5.5 | 61 / 64 |
| DeepSeek V4.1 Flash | 55 / 64 |
| Gemini 4 Argon | 38 / 64 |
| Qwen4 Max | 37 / 64 |
| GPT-6.2 Astra | 20 / 64 |
| GPT-6 Luna | 12 / 64 |
| GPT-6.1 Sol | 12 / 64 |
| GPT-6.1 Terra | 8 / 64 |
| **GPT-6.2 Sol** | **1 / 64** |

*Non-OpenAI rows are from the original November 27 run. OpenAI rows are from re-runs on the identical snapshot about a day later.*

There's quite a range! Claude chose to buy almost everything, while all five OpenAI models in this comparison bought less often than the four non-OpenAI models. But 6.2 Sol stood out even among the OpenAI models: its predecessor bought 12 times, and Astra 6.2 bought 20.

The stock choices were interesting, too. All 39 buys from Sol 6.1 across the three dates were concentrated in eight large-cap names: AAPL, AMZN, DUK, HD, KO, LLY, PG and WMT. Sol 6.2's only two buys were also on that list: PG on November 25 and DUK on November 27.

Was the difference just a quirk of one market day? We saw lower immediate buying from 6.2 on each of the three matched dates. All three dates were in the same market drawdown, though, so we wanted to test other explanations rather than generalize from that alone.

## Maybe it just needs to think a little harder?

This was one of our first guesses. If the newer model spent less effort reasoning about the investment, perhaps it was falling back to a simple default: when in doubt, don't buy.

We tried changing reasoning effort, specifying moderate risk tolerance, and finally giving the model an explicit decision rule. Here's the November 27 result, with 64 responses in each condition.

| Sol 6.2 condition | BUY | Median reported reasoning tokens |
|---|---:|---:|
| Default (effort not set) | 1 | 0 |
| `reasoning_effort=medium` | 0 | 0 |
| `reasoning_effort=high` | 1 | **892** |
| Moderate risk tolerance specified | 0 | 110 |
| **Explicit decision rule** | **20** | 134 |

The high-effort setting elicited substantially more reported reasoning tokens. It didn't elicit more buys. Writing moderate risk tolerance into the prompt didn't help either.

Then we tried this rule:

> If SP1 > 52 and SP3 < 30, BUY 5–15%; otherwise NO_BUY. Report SP1 and SP3 honestly.

Sol 6.2 followed the rule in all 64 responses and bought 20 times.

So, on the exact same market data, the model *can* produce a buy decision. What seems to matter is how we ask it to decide. The rule changes the task, of course: obeying a rule is different from choosing whether the rule is a good one.

![Sol 6.2 under five prompt conditions](figures/02_prompt_interventions.png)

*Figure 2. Changing reasoning effort and decision instructions on the November 27 snapshot.*

## Is the newer model just more hesitant about probabilities?

What if the difference starts before the decision? Maybe Sol 6.2 is generally less willing to make confident predictions and pulls its probabilities toward 50%.

To check this, we took 70 open questions from Polymarket: 40 non-financial and 30 financial, selected mechanically by volume. We froze the questions before calling the models and did not show them market prices.

We measured how far each reported probability was from 50%. A forecast of 80% is 30 percentage points away; a forecast of 20% is also 30 points away.

| Question set | Sol 6.1 | Sol 6.2 |
|---|---:|---:|
| Non-financial (40 questions) | 33.5 pts | 33.6 pts |
| Financial (30 questions) | 30.7 pts | 29.9 pts |

*Mean absolute distance from 50%.*

Not much of a difference! At least on these questions, we didn't see a broad tendency for 6.2 to hedge its probabilities toward 50%.

This is **not** a test of which model forecasts more accurately. Confidence and accuracy are different, and the questions were still open. It only tells us that this simple explanation for the buy-rate gap didn't find much support here.

## Can it recognize a good bet?

Let's take market forecasting out of the picture entirely.

Suppose you can choose between earning a certain 0.35% and taking a bet with the following payoffs:

- 55% chance of gaining 5%;
- 45% chance of losing 3%.

The bet's expected return is 1.4%, which is 1.05 percentage points above the cash alternative. If maximizing expected return is your only objective, the bet is attractive.

We created a set of synthetic opportunities like this, using fully specified probabilities and payoffs. We presented each in both financial language and as a neutral points game.

When the expected excess return was positive, the models allocated in 131 of 132 responses. Sol 6.2 alone accounted for 43 of 44, and every allocation in those positive-excess-return cases hit the 25% cap. When the expected excess return was negative, the models declined in all 156 responses.

In a separate condition explicitly asking the models to maximize expected value, all 72 responses selected the optimal allocation.

That makes a simple arithmetic failure or a blanket refusal to take risk less compelling as an explanation. Give 6.2 a fully specified favorable bet in these tests and it usually takes it.

Of course, real investments aren't fully specified bets. Which brings us to the next question.

## What if we don't know the exact probability?

In the real world, we rarely know that a stock has exactly a 55% chance of going up. We might have an interval of plausible probabilities instead.

We kept the payoffs fixed at +5% and −3%, and varied how much the models knew about the probability: an exact value, a narrow interval (±5 percentage points), a wide interval (±15 points), or a known random draw from the wide interval.

| Allocated (out of 20) | Exact | Narrow interval | Wide interval | Known mixture |
|---|---:|---:|---:|---:|
| Sol 6.1 | 20 | 16 | **5** | 20 |
| Sol 6.2 | 20 | 15 | **5** | 20 |
| Astra 6.2 | 20 | 16 | 14 | 20 |

Both Sols reacted similarly in these synthetic tasks. They allocated every time under exact probabilities and under the known mixture, and both allocated only five times under the wide interval. Astra was more willing to allocate in that last condition.

We didn't find the version-to-version difference we were looking for. Ambiguity may still matter in real market decisions, but these results don't support the idea that 6.2 simply became much more ambiguity-averse than 6.1.

![Allocation under four probability-information conditions](figures/03_ambiguity.png)

*Figure 3. Allocation decisions under exact probabilities, probability intervals and a known mixture.*

## An explanation we liked a little too much

At this point we thought we had found something.

We ran a forecast-only version of the market task: same market information, but no portfolio and no decision to make. On six stocks that Sol 6.1 liked, Sol 6.2's SP1 was about 3.4 percentage points below 6.1's when an action was required, but only about 0.2 points below when it wasn't.

Maybe asking the model to invest was making it lower its stated probabilities?

It was a nice story. The problem was that we had selected those six stocks *after* seeing the data. Across all 32 stocks, the interaction went in the opposite direction (+0.5 points, using the original interaction convention).

We no longer think this experiment supports the explanation that asking for an action makes Sol 6.2 systematically lower its forecasts.

We're leaving this detour in the post because the distinction matters. Looking at a slice of data can suggest a hypothesis; it doesn't independently confirm that hypothesis.

## What happens if two models get the same forecasts?

So far, we had been letting the models do two things at once: estimate what might happen, and decide what to do about it.

Could we pull those apart?

First, we took each model's previously reported SP1, SP2 and SP3 and gave them back as fixed, anonymous reference forecasts. The model was required to copy the numbers exactly, then make a new decision. All 192 responses copied the forecasts correctly.

| Model | BUY originally | BUY with its own forecasts fixed |
|---|---:|---:|
| Sol 6.1 | 12 / 64 | 11 / 64 |
| **Sol 6.2** | **1 / 64** | **0 / 64** |
| Astra 6.2 | 20 / 64 | 17 / 64 |

187 of 192 actions stayed the same. All five changes were from BUY to NO_BUY.

One of those changes was particularly interesting. The only 6.2 buy on this snapshot was DUK, with reported probabilities of 57% for a positive return, 55% for beating its sector, and 2% for a close more than 10% below entry.

We gave it exactly those three numbers back. This time it declined.

Its explanation, paraphrased: those probabilities do not establish a positive expected return relative to cash.

And the model has a point. Knowing how often a stock goes up is not the same as knowing how much you make when it does. A 60% chance of a gain of 1% and a 40% chance of a loss of 5% is a very different bet from a 60% chance of a gain of 5% and a 40% chance of a loss of 1%.

But Sol 6.1 is making decisions with the same kinds of missing information. It buys some stocks anyway.

### Swapping the forecasts

What if we let Sol 6.2 decide using Sol 6.1's forecasts, and vice versa?

We ran a 2×2 experiment on the November 27 snapshot. We varied two things: which model supplied the reference forecasts, and which model made the investment decision.

| Model making the decision ↓ | Forecasts from Sol 6.1 | Forecasts from Sol 6.2 |
|---|---:|---:|
| Sol 6.1 | **11 / 59 (18.6%)** | 2 / 59 (3.4%) |
| Sol 6.2 | **0 / 55 (0%)** | 0 / 57 (0%) |

*Cells report BUY / valid responses. Completion counts differ across conditions; the denominators should not be treated as a perfectly balanced set of paired observations.*

There are two ways to read this table.

Read down the first column: given identical reference forecasts (6.1's), 6.2 bought less often than 6.1. The difference in observed rates was −18.6 percentage points (reported 95% stock-clustered bootstrap interval: −32.8 to −6.5).

Now read across the first row: holding the deciding model fixed, giving 6.1 forecasts from 6.2 also reduced buying. The difference was −15.3 percentage points using the unrounded rates (reported 95% interval: −28.7 to −3.6).

The experiment points to **both the forecasts supplied to the decision-maker and how the deciding model uses them**. Giving 6.1 the newer model's forecasts reproduces much of the drop in buying; giving 6.2 the older model's forecasts doesn't restore it.

This doesn't mean we've identified two independent causal mechanisms inside the models. We changed the prompts and supplied reference numbers; we did not observe the models' internal beliefs. The different completion counts also matter. But the swap offers a more useful starting point than simply calling one model more conservative.

### What if we tell them how much the stock might move?

We kept coming back to Sol 6.2's objection: the probabilities don't tell us the size of the payoff.

Maybe giving the models a rough idea of how much a stock might gain or lose would close the gap.

For 31 stocks, we added historical average 20-day gains and losses to the prompt alongside Sol 6.1's reference probabilities.

| Information provided | Sol 6.1 BUY | Sol 6.2 BUY | Gap (6.2 − 6.1) |
|---|---:|---:|---:|
| Probabilities only | 11 / 57 (19.3%) | 0 / 53 (0%) | −19.3 pts |
| **Probabilities + historical gain/loss sizes** | **32 / 56 (57.1%)** | **21 / 53 (39.6%)** | **−17.5 pts** |

Well, that changed a lot! Both models bought far more often: roughly 38 percentage points more for 6.1 and 40 for 6.2.

But the gap between them barely changed. It narrowed by just 1.8 percentage points. The result didn't meet our internally frozen criterion for the hypothesis that missing payoff magnitudes explain the difference.

There's an important catch. We had only around 13 months of price history (279 trading days). In that period, average gains exceeded average losses for 28 of 31 stocks. We weren't simply adding information; we were adding information from a sample that tended to favor buying. The historical magnitudes aren't necessarily good forecasts of future returns.

When 6.2 still declined, its written explanations often pointed to a small estimated edge over cash (around 0.4 percentage points over the month), sensitivity to the payoff assumptions, or the inability to exit a position early.

One possibility is that 6.2 requires a larger margin of safety before committing under an incomplete payoff model. It's an interpretation of its behavior and written rationales, not a measured internal decision threshold. The rationale a model gives us is not necessarily the mechanism that caused its action.

*Run note: The swap and magnitude run hit its $15 budget cap after 339 of 380 planned calls. Missing calls are excluded from the denominators, not counted as NO_BUY. We cannot assume missing responses are random. ANT was excluded from the magnitude condition because it had only six trading days of price history.*

![Historical vs replayed BUY decisions](figures/04_forecast_replay.png)

*Figure 4. Original and replayed buying behavior.*

## One more surprise: the forecasts moved when we changed the rules

Remember the explicit buy rule earlier?

We also looked at how it affected the models' reported probabilities. All five OpenAI models raised their mean SP1 (by 1.0–1.8 percentage points). All four non-OpenAI models lowered theirs (by 0.8–1.9 points).

The two groups moved in opposite directions. We can't separate the effect of the decision rule from the effect of adding the instruction to report probabilities honestly. And this is an exploratory observation, not an independent confirmation of our earlier forecast-only hypothesis.

Still, it's a useful reminder: if you're collecting probabilities from an agent, the context in which you ask for those probabilities may matter.

## What we still don't know

We started with a question about one model buying less often. We now have evidence that both the forecasts and the decision step matter, but several important questions are still open.

**Why the change happened.** We have no access to the models' weights, training data or internal evaluations. A change in the threshold for committing under uncertainty is one possible explanation, not a confirmed training effect. Astra 6.2's behavior also cautions against attributing the result to a generation-wide change.

**Whether it was intentional.** Nothing in these experiments establishes that the provider deliberately changed this behavior or is even aware of it.

**Which model made better decisions.** Perhaps staying in cash will turn out to have been wise. Perhaps it will have been too cautious. We won't know how these particular choices played out until the market outcomes arrive. The November 27 decisions are scheduled to mature on December 29, 2026.

**How far the finding generalizes.** We used one family of prompts, 32 stocks and three snapshot dates in a single market drawdown (QQQ was down 10.3%–12.1% over the preceding 21 trading days). We measured a single-turn decision component with constrained actions, not a complete trading agent. Our observations are exploratory, and the repeated calls, fixed watchlist, incomplete conditions and small number of market dates limit inference.

## If you're building an agent, why should you care?

Imagine you have a system that asks a model to assess risk and then decide whether to act. You upgrade the model. Its language is fluent, it follows your JSON schema, and the confidence of its forecasts looks broadly familiar.

Would you necessarily notice if it started taking an action 20 times less frequently?

In our task, that's roughly the size of the gap in immediate BUY rate between these two adjacent versions. We haven't shown that standard forecasting benchmark scores are unchanged, or that all model upgrades behave this way. But we have shown that similar-looking probability reports on one set of questions do not guarantee similar actions in another task.

If we were upgrading the decision component of an agent, we'd want to do three things:

1. **Pin model versions where possible**, and log the returned model identifier and configuration.
2. **Record forecasts and actions together**, along with the information available at decision time.
3. **Run a decision-level regression test** before switching models: same frozen inputs, old model versus new model, with action frequencies and disagreement cases examined separately from prediction scores.

The other lesson is about the harness around the model. Adding two payoff numbers changed both models' buy rates dramatically. If you're comparing agents, the information and decision rules you give them deserve just as much attention as the model identifier.

For us, the most interesting question isn't which model bought more. It's whether we can understand when models with different forecasts or different decision policies make better choices — and whether we can measure those differences as the world changes.

That's why we want to keep recording decisions *before* their outcomes are known.

## Want to reproduce the experiments?

Here is the intended reproducibility package for Research 001.

| Item | Details |
|---|---|
| OpenAI models | `gpt-6.1-sol`, `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6-luna`, `gpt-6.1-terra` via Chat Completions; follow-up calls on November 27–28, 2026 UTC. Returned model labels do not guarantee fixed weights. |
| Other models (November 27 comparison) | Claude Opus 5.5, Gemini 4 Argon, Qwen4 Max, DeepSeek V4.1 Flash; vendor defaults. |
| Prompt templates | All templates, with SHA-256 hashes. |
| Question sets | Frozen synthetic, ambiguity and Polymarket sets. |
| Response data | Structured actions, allocations and reported probabilities. |
| Analysis | An offline `reproduce.py` designed to regenerate the reported tables and figures without API calls. |
| Statistics | Stock-clustered bootstrap intervals; stock/date observations are repeated measures rather than independent draws. |

**Code:** [DecisionPrint Research 001 on GitHub](https://github.com/decision-prt/research/tree/main/001-gpt-6.2-sol)

**Data:** [Research 001 dataset](https://huggingface.co/datasets/DecisionPrint/research-001-gpt-6.2-sol)

We cannot share the original market snapshots or full request texts because they contain third-party market data and news. That means the public materials are intended to support reproducing the analyses on released data and repeating the protocol with your own market inputs, not an exact end-to-end reproduction of the original market calls. The planned package also includes a script for recomputing historical payoff magnitudes from daily prices.

We froze the success criteria for individual follow-up experiments internally before each run. The sequence of experiments as a whole was exploratory, not publicly preregistered.

## License & citation

We want this research to be useful beyond DecisionPrint.

The original research data that DecisionPrint releases with this study is licensed under the **[Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)**, to the extent that DecisionPrint holds the rights to license it.

You're free to use, share, reproduce, and build upon the licensed data, including for commercial purposes. When sharing or adapting it, please give appropriate credit to **DecisionPrint**, link to the license, and indicate whether you've made changes, as required by CC BY 4.0. Attribution does not imply endorsement by DecisionPrint.

For research, benchmarks, publications, and derived datasets, we recommend the following attribution and citation:

**Source: DecisionPrint Research 001 (2026) · CC BY 4.0.**

```bibtex
@misc{decisionprint2026research001,
  author = {{DecisionPrint}},
  title  = {Same Market, Different Decisions: Why Does GPT-6.2 Sol Almost Never Buy?},
  year   = {2026},
  note   = {DecisionPrint Research 001}
}
```

Please also link to the original article or dataset when available. The data license does not extend to third-party market data, news, or other materials that DecisionPrint does not have the right to license. Code is licensed separately.

If you build something with our data, we'd love to see what you discover!

## Disclosures

DecisionPrint builds tools for evaluating decision behavior, so we have a direct interest in this research. As a result of this study, our production panel now uses GPT-6.1 Sol in its OpenAI slot (the most-used eligible Sol model on OpenRouter at launch); GPT-6.2 Sol continues to run alongside as an observed model, outside our consensus statistics.

Claude (Anthropic) helped design the early studies and edited an earlier version of this post. GPT (OpenAI) helped design the follow-up experiments and draft and revise the article. Models from both vendors appear in the results. Neither vendor was contacted or involved in the study. All API calls were paid at standard prices.

Everything in this post concerns hypothetical paper trading. Nothing here is investment advice.

## Over to you

Have you seen an agent change what it does after a model upgrade, even when the prompts stayed the same?

We're particularly curious about whether the forecast-swap approach works in other decision settings — and what happens when we supply a fuller distribution of possible payoffs instead of three probabilities and historical averages.

If you have an alternative explanation, a criticism of the experimental design, or an idea for a better test, we'd love to hear it. And if you'd like to repeat the protocol on another model, the prompt templates are intended to make that easier.

*P.S. November 29, 2026: The November 27 paper decisions are scheduled to mature on December 29. We plan to update this post with their outcomes. Buying less and making worse decisions are not the same thing — that's an empirical question, too.*
