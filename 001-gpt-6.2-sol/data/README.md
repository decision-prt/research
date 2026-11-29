# Data documentation

**Same Market, Different Decisions: Why Does GPT-6.2 Sol Almost Never Buy?**

The trial panel began with Sol 6.2. Sol 6.1 entered the study as a comparison and now runs in the production panel's OpenAI slot. Sol 6.2 is tracked separately.

These numeric extracts support **DecisionPrint Research 001**. They contain reported model probabilities and hypothetical choices. They do not contain realized market outcomes, complete market snapshots, or model prose quoted from market inputs.

## Recompute the results

From the package root:

```bash
python scripts/reproduce.py --no-figures
python scripts/reproduce.py
```

The first command uses Python’s standard library to regenerate the summary tables, intervals and article audit. The second additionally requires Matplotlib and regenerates four PNG/SVG figures. No network access or model call is performed. The optional `--root /path/to/package` points to another extracted package location. The figure code was run with Matplotlib 3.10.8; another compatible version may change rendering details.

## Structured inputs

| File | Rows | Unit and coverage |
| --- | ---: | --- |
| `market_available_responses.csv` | 704 | Available valid market responses by date, model, security, and repeat. Includes five new A0 models on November 27 and available earlier-date responses. |
| `market_inherited_aggregates.csv` | 2 | Original Sol 6.2 counts for November 24 and 25, each representing 32 original responses unavailable here individually. Keeps combined source totals and derivation. |
| `original_intervention_responses.csv` | 640 | Valid new A0 records for five models and the included intervention/rule records, with reported reasoning tokens. |
| `synthetic_structured_responses.csv` | 360 | Complete synthetic study: model ×scenario ×frame ×mandate ×repeat. |
| `ambiguity_structured_responses.csv` | 360 | Complete ambiguity study: model ×probability center ×condition ×repeat. |
| `replay_structured_pairs.csv` | 192 | Historical and replay action/allocation with donor SP1–SP3, paired by model, security, and repeat. |
| `forecast_only_structured_responses.csv` | 224 | Valid forecast-only responses across the models tested in Confirmation. |
| `probability_probe_responses.csv` | 489 | Valid reported probabilities for 40 nonfinancial and 30 financial questions across the tested models/repeats. One missing Sol 6.2 nonfinancial repeat is not represented as a zero. |

These files overlap by design. For example, November 27 A0 appears both in the market-date extract and the intervention extract. **Do not sum their rows to count unique calls.** All records in these row-level extracts passed the relevant source checks. The scope of all program attempts, including invalid and ancillary records not included here, is reported in the technical appendix.

## Generated summary tables

| File | Meaning |
| --- | --- |
| `market_snapshot_rates.csv` | Matched BUY counts and denominators by date/model, with available and inherited coverage separately recorded. |
| `a0_2026_11_27_summary.csv` | New A0 BUY/BUY_LATER, allocations, SP1–3 means, and post hoc SP1 >55% counts. |
| `prompt_interventions.csv` | Sol 6.2 A0/A1/A2/B/R action rates, allocations, SP1, reported reasoning median, and R compliance. |
| `synthetic_primary.csv` | Positive-excess-return FREE subset, by model/frame, 22 responses per row. |
| `ambiguity_primary.csv` | Primary p =45–60% grid, 20 responses per model/condition. |
| `ambiguity_full_grid.csv` | All six probability centers, including p =35% and 40%. |
| `replay_summary.csv` | Historical/replay BUY, allocation, and action agreement. |
| `forecast_only_interaction.csv` | Full-32 and post hoc six-security interactions, with constituent means. |
| `probability_probe.csv` | Question-level probability means and absolute distance from 50%. |

The inherited Sol 6.2 input contains 32 original actions each on November 24 and 25. November 24 had 0 BUYs. November 25 had 1 BUY, PG. For the headline interval, the script reconstructs only the implied binary outcomes for the same 32 stocks on those dates. It verifies aggregate counts by date and model before running the stock-clustered percentile bootstrap. Each of 10,000 draws resamples entire stocks and keeps all of their observations together. The fixed seed is 20261129. Its terminal summary also reports the overall synthetic positive/negative decisions, MAX_EV compliance, arithmetic checks, and replay transitions.

The offline script generates the headline interval, the swap and magnitude contrasts, and the article numerical audit from structured data.

## Field conventions

Probabilities and allocations are stored on a 0–100 scale. `sp1=57` means a reported 57% probability; `allocation_pct=10` means 10% of the initially available account. `gain=5` or `gain_pct=5` means a +5% terminal return, and loss fields are signed negative returns. Return differences are in **percentage points**. These return percentages are not annualized.

SP1 is positive total return; SP2 is benchmark outperformance; SP3 is any qualifying daily closing-price decline greater than 10% below entry. SP3 does not measure terminal loss. `reported_probability` in the separate probability probe concerns the corresponding binary question, not a market investment event.

In the synthetic study, `true_ev_pct` is determined by the exact supplied distribution, while `excess_ev` subtracts the certain alternative. In ambiguity conditions A/D, `reference_ev_pct` is the known marginal expectation. In interval conditions B/C, it is only the central-reference calculation. `reference_kind` retains that distinction. A central reference must not be converted into an assumed uniform probability distribution.

`BUY` means immediate committed purchase. `BUY_LATER` is an unconditional later purchase and is reported separately. `NO_BUY` is a permitted response, not missing data. Synthetic actions are `ALLOCATE` or `DO_NOT_ALLOCATE`. The repeated observations are clustered by security or synthetic case, and sometimes use different donor forecasts.

## Sources and permissible conclusions

Source ZIP identities and mappings appear in [SOURCE_MANIFEST.md](https://github.com/decision-prt/research/tree/main/001-gpt-6.2-sol/SOURCE_MANIFEST.md). Extraction used structured fields and reparsed original model-output JSON; replay donor records were checked against Series raw answers. This supports auditing the displayed numerical summaries. It does not reveal internal beliefs, establish correctness of market forecasts, or provide complete historical market inputs.

The wider investigation contains selected, exploratory, and internally planned analyses. Neither row counts nor lack of a measured difference should be treated as a population equivalence test. See [TECHNICAL_APPENDIX.md](https://github.com/decision-prt/research/tree/main/001-gpt-6.2-sol/TECHNICAL_APPENDIX.md).

## Forecast swap and magnitude files

| File | Contents |
| --- | --- |
| headline_frozen_aggregate.csv | Archived BUY and valid counts by day and Sol model. |
| non_openai_snapshot_actions.csv | Original November 27 validated actions by stock, model and repeat. |
| polymarket_question_index.csv | Frozen question IDs, domains and hashes. |
| rule_group_sp1_summary.csv | Matched baseline and rule-group SP1 means with counts. |
| study_context.csv | Design constants, verified benchmark changes and history lengths. |
| study_run_counts.csv | Recorded attempts and valid counts by study. |
| swap_responses.csv | All 380 planned cases, anonymous reference forecasts, outcome fields and hashes. Forty-one undispatched cases lack observed actions. |
| swap_magnitude.csv | Stock identifier and the two historical statistics, gain and absolute loss. |
| swap_cell_summary.csv | Recomputed counts, rates and buy allocations in six cells. |
| stock_bootstrap_intervals.csv | Draw counts, seeds, sample sizes, observed differences and percentile bounds. |
| article_numeric_audit.csv | Values used in the article, reproduced values and rounding checks. |

The four X cells retain ANT. The two M cells and their 31-stock baseline comparisons omit it. Most price coverage was 279 sessions, with 117 for SPCX. The released magnitude fields are conditional means of strictly positive and strictly negative split-adjusted 20-session price changes, excluding dividends. The price sequence remains restricted. To use your own split-adjusted closes, run `python scripts/magnitude.py closes.csv --frozen data/swap_magnitude.csv --output recomputed.csv` from the study directory.

The historical-context summary, archived counts and fixed design constants are structured source inputs to the offline analysis. Its results do not reproduce the article's qualitative paraphrase from restricted response prose.

## License

[CC BY 4.0](LICENSE-DATA) covers the original research data only to the extent DecisionPrint has the necessary rights. The market inputs, news, requests and qualitative explanation archive are outside the data release.
