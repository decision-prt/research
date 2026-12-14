# The Print Weekly · Issue 002 — data and scripts

Week of entry batches **2026-11-30 to 2026-12-04 (US/Eastern)**, Panel A, run status PRODUCTION.

- Article: https://decisionprint.com/weekly/002 (canonical) · LinkedIn: [link added at publication]
- Code: MIT. Data: CC BY 4.0.

## Files

| File | What it is |
|---|---|
| `data/decisions.csv` | One row per sealed Print (1,092 rows): the decision, its size, its three standard probabilities, the model's self-rated confidence, the cost, the seal time, the SHA-256 and the Ed25519 signature. Reasoning text and market inputs are **not** included. |
| `data/summary.json` | Core statistics for the sealed Prints, produced by `scripts/weekly_stats.py`. |
| `data/production_public_key.pem` | DecisionPrint's production signing key (SHA-256 `5bd641ef…48b9`). |
| `scripts/weekly_stats.py` | Recomputes `summary.json` from `decisions.csv`. |
| `scripts/verify_signatures.py` | Checks every row's signature against the public key. |
| `scripts/issue002_extra.py` | Computes supplementary statistics and outputs aggregates only. |
| `data/issue002_extra.json` | Aggregate output from `scripts/issue002_extra.py`. |
| `scripts/make_cover.py` and `figures/` | The cover chart, its source script and the aggregate counts used to draw it. |

```
python3 scripts/weekly_stats.py data/decisions.csv > summary.json
python3 scripts/issue002_extra.py data/decisions.csv
python3 scripts/make_cover.py data/decisions.csv figures/
pip install cryptography
python3 scripts/verify_signatures.py data/decisions.csv data/production_public_key.pem
```

The signed message is the ASCII string `DecisionPrint/v1/print`, followed by one NUL byte and then the 32-byte SHA-256 digest of the sealed Print. Each day's Prints are also included in a public daily anchor: https://github.com/decision-prt/print-anchors

## Column definitions

- `action`: `BUY_FULL` buys at entry. `BUY_LATER` commits to buy after `delay_trading_days`. `NO_BUY` stays in cash.
- `size_pct`: position size as a percentage of a $1,000,000 paper portfolio, capped at 25. It is 0 for `NO_BUY`.
- `sp1_return_positive`: the model's probability (0–100) that the stock's return over 20 trading days is positive.
- `sp2_beat_benchmark`: the model's probability that the stock beats its benchmark over the same 20 days.
- `sp3_mae_gt_10pct`: the model's probability that, within those 20 days, the stock at some point trades more than 10% below the entry price.
- `confidence`: the model's own rating of its confidence, from 0 to 100.
- `cost_usd`: the model-call cost recorded in the sealed Print, in USD. It can include earlier failed attempts on the same task.
- `role`:
  - `MAIN` rows count in the panel's consensus figures.
  - `OBSERVED` rows run alongside the panel but stay outside its consensus figures.
  - `REPLICATE-1` rows repeat the same question with identical input (2026-12-04 only).

## Known defect in this week (read before using the data)

Batches **2026-12-03 and 2026-12-04** were decided from snapshots that contained **no price history, no benchmark prices and no news**. Our market-data provider had started rejecting our access key, and our pipeline passed the incomplete snapshots to the models anyway. These 543 rows are flagged `input_defect = NO_PRICE_NO_NEWS`.

DecisionPrint committed to the following on 2026-12-07, before any of these decisions matured: the flagged rows are excluded from all headline statistics and from matured-result statistics, and they are reported separately. The sealed records themselves are unchanged.

## Coverage

Every sealed Print is included, including decisions by a model on a stock issued by its own vendor or the vendor's parent company (ANT, GOOGL, BABA). We do not analyse or comment on those decisions until our pre-registered criterion for vendor affiliation has been judged.

We expected 1,376 tasks and sealed 1,092 of them. For the five MAIN models, we sealed 678 of 800. Failed tasks are not in this file. Results from re-running them later are not Prints, because they were not sealed on time, and they are not included.

## Corrections

None yet. Any correction will be added here with a date, and the original text will be kept in the git history.
