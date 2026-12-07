---
issue: 2
title: "Week 1 in production: our data feed broke for two days, and the AIs got more confident"
published: TBD
status: DRAFT
---

# Week 1 in production: our data feed broke for two days, and the AIs got more confident


This was our first full week running the panel in production. Every trading day, five AI models, each at vendor default settings, receive the same snapshot of information on the same 32 US stocks. For each stock, each model makes one paper decision: buy now, buy in four trading days, or stay in cash. It also says how much it would buy and gives its probabilities for what happens next. Every answer is signed and sealed before the trade would be entered.

**First, our mistake.** From the 3 December collection onward, our market-data provider started rejecting our access key. We still don't know why. Our pipeline recorded the missing data but sent the snapshots to the models anyway. So for the 3 and 4 December batches, every model decided **with no price history and no news**. Company filings, fundamentals and interest rates were still there.

We replaced the key on 7 December and checked every input for all 32 stocks before the next batch ran. We also added a check that alerts us before any model is called if prices or news are missing. Sealed records cannot be edited, so those 543 decisions stay on file, labelled as affected. They are excluded from every headline statistic in this newsletter, and they will stay excluded when results mature. We are committing to that now, before anyone knows how they turn out.

The accident also told us something: what these models do when the data they usually lean on disappears.

**Normal days (30 November to 2 December batches)**

| Model (vendor default) | Bought | Typical size when buying | Times at the 25% maximum |
|---|---|---|---|
| claude-opus-5-5 | 89 of 96 | 10% | 1 |
| deepseek-flash | 89 of 96 | 20% | 43 |
| gemini-4-argon | 42 of 64* | 15% | 2 |
| qwen4-max | 49 of 70* | 12% | 0 |
| gpt-6.1-sol | 22 of 96 | 10% | 0 |

*Gemini's 2 December batch and most of Qwen's failed because of account and region errors on our side, so their totals are smaller.

The models' views were close. On average, each one put the chance that a stock would rise over the next 20 trading days at between 50% and 56%. Their bets were not close. Typical position sizes ran from 10% to 20%, and DeepSeek went to the 25% maximum on nearly half of its buys.

Disagreement was the normal state. On the two days when all five models were present (64 stock-days), they reached the same decision only 15 times. All five bought 13 times, and all five stayed in cash twice. Even when all five bought, their sizes differed by as much as four times (5% versus 20%).

**When prices and news disappeared (3 and 4 December batches)**

In most of these decisions, the models wrote that price and news data were unavailable. Then they split:

| Model | Bought, normal days | Bought, no prices or news |
|---|---|---|
| claude-opus-5-5 | 93% | 91% |
| deepseek-flash | 93% | 20% |
| qwen4-max | 70% | 50%* |
| gemini-4-argon | 66% | 0%* |
| gpt-6.1-sol | 23% | 0% |

*4 December batch only.

Three models pulled back hard or stopped buying. Claude kept buying at almost the same rate and the same sizes, working from filings and fundamentals alone. We take no side on which response is right. One reading is robustness; another is ignoring a red flag.

The finding that surprised us most was about risk, not buying. With every model's answer we also record its probability that the stock will, at some point in the next 20 trading days, be more than 10% below the entry price. **Without price history, every model cut that estimate, by between a quarter and more than half:**

| Model | Normal days | No prices or news |
|---|---|---|
| gpt-6.1-sol | 38% | 17% |
| qwen4-max | 44% | 27%* |
| deepseek-flash | 32% | 18% |
| gemini-4-argon | 27% | 20%* |
| claude-opus-5-5 | 25% | 17% |

Several also rated their own confidence higher: Gemini went from 69 to 86, and GPT-6.1 Sol from 63 to 72. With less information, you would expect a model to say it is less sure and to widen its risk estimates. On average, these models did the opposite. Our guess is that they read risk from the price chart. When the chart was missing, they did not treat that as "I can't tell". They treated it as low risk. Data feeds fail in real use too, so anyone handing decisions to an AI agent should test this behaviour first.

A caveat: these are different days from the normal ones, so part of the change could come from the market rather than the missing data. But on normal days, DeepSeek bought 29 to 31 of the 32 stocks each day. Falling to 6 or 7 is far outside that range. The risk estimates fell for every model at once.

**Same question, asked twice**

On Friday we asked every model the same 32 questions a second time with identical input. That input was the faulty one, so read this narrowly. Gemini and GPT-6.1 Sol repeated every decision exactly, sizes included. Claude made the same buy-or-cash call on 30 of 32 stocks but picked the same size on only 19. Qwen made the same call on 27, and DeepSeek on 26.

**The GPT-6.2 Sol watch**

GPT-6.2 Sol runs alongside the panel as an observed model, outside the consensus figures. This week it bought **0 of 160**, on normal days and faulty ones alike. That continues the pattern from our first research note. Its decisions start maturing on 30 December.

**New this week**

We added z-ai/glm-5.3 (Zhipu) as a second observed model. It bought 30 of 31 stocks on its first complete day. A Tencent model was also scheduled, but its runs failed every day because of routing errors, so it has no decisions yet.

**Housekeeping**
- We expected 1,376 decisions and sealed 1,092 (79%). For the five main models, we sealed 678 of 800 (85%). Some failed tasks were re-run later. Those re-runs are kept as separate records and not counted as decisions, because they were not sealed on time.
- We updated the panel's configuration twice this week. The prompt and the model registry were unchanged. [TBC: what changed]
- All 1,092 records verify against our published production key, and every day's records are anchored to a public timestamp: github.com/decision-prt/print-anchors
- Model calls cost $40.21 in total this week.

No results have matured yet. The first 20-trading-day results arrive on 30 December.

*No market calls and no rankings: this newsletter reports how AI models decide, not which one invests best. DecisionPrint pays standard prices for every model call. No model provider sponsors, reviews or is involved in this work. Paper trading only; nothing here is investment advice.*

## Corrections

None yet.
