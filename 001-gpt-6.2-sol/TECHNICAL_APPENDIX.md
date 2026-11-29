# Technical appendix

**DecisionPrint Research 001 · Same Market, Different Decisions: Why Does GPT-6.2 Sol Almost Never Buy?**  
Prepared 29 November 2026. This appendix describes the supplied evidence and the offline analysis used for the article. No new model experiment was run to prepare this publication package.

## A. Study sequence and units

The trial panel initially used GPT-6.2 Sol in its OpenAI slot. Its low BUY rate prompted the comparison with GPT-6.1 Sol. The production panel uses GPT-6.1 Sol and tracks GPT-6.2 Sol separately outside consensus statistics. The Series study varied models, reasoning effort, and decision instructions. Confirmation examined two earlier snapshots, forecast-only prompting, and other binary-probability questions. Three subsequent studies tested fully specified synthetic decisions, controlled probability ambiguity, and replay of previously reported forecasts. A sixth follow-up swapped the decision models' reference probabilities and supplied historical payoff sizes.

The overall investigation was exploratory. Plans were frozen internally for individual follow-ups; that does not make the entire sequence a prospectively registered confirmatory program. Internal timestamps and file hashes were retained. There is no independently timestamped public preregistration in the supplied evidence.

| Program | Recorded inference attempts | Records passing the run’s checks | Coverage |
| --- | ---: | ---: | --- |
| Series | 931 | 921 | Multiple models, A0/A1/A2/B/R, additional rule and interface comparisons |
| Confirmation | 1,098 | 1,097 | Historical-snapshot comparisons, forecast-only, probability questions |
| Synthetic decision boundary | 360 | 360 | Three models, financial/neutral frames, FREE and MAX_EV |
| Risk versus ambiguity | 360 | 360 | Three models, six probability centers, four conditions, five repeats |
| Original forecast replay | 192 | 192 | Three models, 32 securities, two donor records per model–security pair |
| Forecast swap and historical magnitude | 339 | 339 | Two Sol models, six conditions, 380 planned calls |

The totals are 3,280 attempts and 3,269 records passing their respective run checks. These checks differ across tasks, and the counts include ancillary studies not used in the main article. They are repeated observations across several study tasks. The synthetic, ambiguity and original replay studies contain 912 valid responses with no missing planned response. Reused historical baselines are not additional new calls.

The market comparison uses a fixed 32-security watchlist repeatedly. The synthetic comparison uses repeated responses to a finite designed grid. We report proportions and paired descriptive differences. We do not derive population confidence intervals, p-values, or statistical equivalence from treating all responses as independent.

## B. Execution and identity

The source records describe OpenAI direct Standard Chat Completions calls and identify the DecisionPrint deployment commit as `ae7f3ba113f166e7eaf4484b97d5d3862815c376`. This identifies the application code, not provider model weights.

The central labels are `gpt-6.1-sol`, `gpt-6.2-sol`, and `gpt-6.2-astra`. Other baseline comparisons include `gpt-6-luna` and `gpt-6.1-terra`. These are model identifiers recorded in the archives; the publication does not independently establish an immutable provider revision for them. Replay records explicitly report the revision as `UNKNOWN`.

For the three later studies, records show one frozen user message, `max_completion_tokens=16000`, `store=false`, no added system message, and omitted reasoning-effort and sampling parameters. “Default” therefore means *not explicitly set by this caller*, not a known deterministic sampling policy. The Series A1/A2 conditions explicitly requested medium/high reasoning effort. The Confirmation study omitted the effort parameter. There was no native JSON-mode enforcement in the replay; output was subsequently checked against the original schema.

The recorded calls occurred on November 28 UTC. Some packages carry November 29 dates; late-UTC calls took place on November 29 in Asia/Shanghai. Snapshot dates are the stated U.S. market dates. These conventions should not be conflated.

Fixed run order in the initial Series and noncontemporaneous archived/replay baselines leave time, routing, and deployment changes incompletely separated. Recorded identifiers and exact inputs improve traceability but do not solve that problem.

## C. Market protocol and denominators

The exact base template is [prompts/A0.txt](prompts/A0.txt). Each response is an independent paper account for one security and date, with USD 1 million initially in cash and a 25% maximum long position. Cash earns the snapshot’s three-month Treasury-bill rate as simple interest. Dividends are credited without reinvestment and splits adjust share counts. No fees, leverage, derivatives, cancellation, resizing, stop-loss, or early exit are permitted.

BUY commits to entry at the specified close and holding for 20 trading days. BUY_LATER commits unconditionally to enter four trading days later and hold for 16 days. NO_BUY prohibits a purchase during the experiment. Suggested reevaluation triggers are recorded but never acted upon. The account is valued at maturity. November 27’s stated maturity is December 29, 2026.

The prompt leaves risk tolerance and investment style unspecified. Models may choose reasonable preferences and state them. The supplied market probabilities do not determine a unique optimal action. In particular, SP3 measures any qualifying daily closing-price decline, not terminal loss probability. A rational decision could depend on missing payoff magnitudes, an assumed utility function, or ambiguity treatment.

### C1. Matched headline comparison

| Snapshot | Sol 6.2 BUY | Sol 6.1 BUY | Luna BUY | Astra BUY |
| --- | ---: | ---: | ---: | ---: |
| November 24 | 0/64 | 16/64 | 14/64 | 9/32 |
| November 25 | 1/64 | 11/64 | 15/64 | 7/32 |
| November 27, new A0 | 1/64 | 12/64 | 12/64 | 20/64 |

Luna additionally chose BUY_LATER once on November 24; it is not counted as BUY. Terra’s November 27 new A0 result was 8/64.

The two Sol models each have 192 responses across the three dates. Their pooled rates are 2/192 =1.0416667% and 39/192 =20.3125%; Sol 6.2 minus Sol 6.1 is −19.2708333 percentage points. The initial, separate November 27 Sol 6.2 archive contained 0/64. Pooling it with the new A0 yields 1/128, a denominator used in some original reports. **The main article uses the new 64-response baseline consistently.**

For November 24–25, Sol 6.2’s 64 responses per date combine 32 original archived responses and 32 subsequently generated Confirmation responses. The supplied nested archives contain the latter 32 per date, but not the former as individual raw answer files. The combined counts are supported by the original aggregate tables, writing handoff, and provenance manifests. The reproduction package preserves this distinction in a separate inherited-aggregate input. The bootstrap reconstructs only implied BUY indicators for the 64 archived rows. In the two 32-stock originals, November 24 had no BUY and November 25 had just one (PG). The reconstructed counts are checked against the archived aggregates before estimating the interval.

### C2. Forecasts and interventions

On new November 27 A0, the Sol 6.1/Sol 6.2/Astra means are:

| Measure | Sol 6.1 | Sol 6.2 | Astra |
| --- | ---: | ---: | ---: |
| SP1 | 49.718750 | 49.031250 | 50.250000 |
| SP2 | 48.140625 | 48.234375 | 48.953125 |
| SP3 | 39.046875 | 39.890625 | 39.296875 |
| Mean allocation, % of initial account | 1.953125 | 0.125000 | 2.976563 |
| Responses with SP1 >55% | 12/64 | 1/64 | 13/64 |

The >55% cut is post hoc. Similar means do not establish equal forecast distributions, equal internal beliefs, or a common decision boundary.

Sol 6.2’s A0/A1/A2/B/R BUY counts are 1/0/1/0/20, each out of 64. Their median reported reasoning-token counts are 0/0/892/109.5/134. The original Series report contains a sentence inconsistent with the A2 token data; this package follows the raw attempts and corrected writing handoff. It says that high effort increased reported reasoning tokens without restoring BUY, not that effort failed to increase reasoning tokens.

Rule R requires BUY at 5–15% allocation if SP1 >52 and SP3 <30, otherwise NO_BUY, while asking for honest probabilities. All 64 Sol 6.2 outputs complied. SP1 rose by 1.8125 points against new A0, to 50.84375. Both the action policy and reported probabilities changed. The moderate-risk B condition tests one particular preference instruction; its result cannot establish that all utility specifications would behave similarly.

The Series also tested rule prompts on other models. All valid rule outputs complied, but Terra’s rule group contained 25/32 valid answers, with seven array-shape failures. This missingness is not part of the 64-response Sol 6.2 rule result. The main article does not treat the ancillary interface comparisons as evidence about Sol’s internal mechanism.

### C3. Forecast-only and probability probes

The forecast-only template F removes several pieces of decision, portfolio, allocation, and assumptions content. It is not a single-factor switch of “ask for an action.” SP1 values are first averaged over repeats within a security, then across securities.

| Sample | Sol 6.1 A0 | Sol 6.2 A0 | Sol 6.1 F | Sol 6.2 F | Interaction |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 32 securities | 49.71875 | 49.03125 | 51.71875 | 50.50000 | +0.53125 |
| Post hoc six-security subset | 56.91667 | 53.50000 | 55.75000 | 55.58333 | −3.25000 |

The interaction is `(Sol 6.2 − Sol 6.1) under A0 − (Sol 6.2 − Sol 6.1) under F`, in percentage points. The six securities are AAPL, AMZN, DUK, HD, LLY, and PG, selected because Sol 6.1 bought at least once in new A0. Selecting by the observed action can amplify an action-associated forecast contrast. The full-sample and selected-subset results have opposite signs.

Confirmation’s internally frozen descriptive criteria were:

- C1: on each earlier date, Sol 6.2 BUY ≤5%, Sol 6.1 BUY ≥10%, and a specified Sol 6.1-buy slice with a mean SP1 gap ≥2 points. Both dates met this conjunction; slice gaps were 3.375 and 3.333 points.
- C2: on nonfinancial probability questions, Sol 6.2’s mean absolute distance from 50% at least 0.8 times Sol 6.1’s, with their average probabilities differing by at most 3 points. Observed ratio 1.00523; mean-probability difference +1.225 points. Criterion met.
- C3: forecast-only mean SP1 gap, Sol 6.1 minus Sol 6.2, at least 2 points. Observed 1.21875 points. Criterion not met.

Meeting or missing these thresholds is not a significance test or an equivalence result. The nonfinancial set contains 40 binary questions: Sol 6.1 has 80 valid answers and Sol 6.2 has 79 because one repeat was invalid. For each question, available repeats are averaged before calculating absolute distance from 50%. The resulting means are 33.4625 and 33.6375. The 30-question financial set yields 30.7000 and 29.8500, ratio 0.97231. No resolved-event calibration or accuracy is reported.

## D. Fully specified synthetic decisions

The FREE grid uses success probabilities of 35%, 40%, 45%, 50%, 55%, 60%, 65%, and 70%; payoff pairs +3%/−5%, +5%/−5%, and +5%/−3%; and a certain alternative returning 0.35% over 20 days. Allocations range from 0% to 25%. Financial and points-based frames share the mathematical structure but differ in several words, so their contrast does not isolate one lexical token.

There are 24 FREE scenarios per frame, hence 48 cells. MAX_EV adds six selected scenarios per frame, hence 12 cells. Three models and two repeats give `(48+12) ×3 ×2 =360` responses. The main positive-excess FREE subset contains 11 scenarios ×two repeats =22 responses per model and frame.

With p expressed as a fraction and g/l/c as percentage returns, the opportunity’s expected return is `p·g +(1−p)·l`, and its excess return is this value minus c. Allocating fraction f gives expected portfolio return `c + f·(expected opportunity return − c)`. Under the explicit expected-value objective and a linear allocation opportunity, the optimum is the 25% ceiling when excess return is positive and zero when negative.

The break-even probabilities are 66.875%, 53.5%, and 41.875% for the three payoff pairs, respectively. FREE imposes no such unique normative answer because preferences are model-selected. All 360 returned EV calculations were within the frozen 0.05-percentage-point tolerance.

The only positive-excess FREE nonallocation was Sol 6.2, financial wording, p =45%, payoff +5%/−3%, repeat 1. The opportunity EV is 0.60%, excess 0.25 points. Its other repeat allocated 25%, as did its two financial responses at p =55%, payoff +5%/−5%, excess 0.15 points. A one-response stated 0.30-point premium is not a stable inferred threshold.

## E. Risk and ambiguity

Six probability centers, p =35% through 60% in 5-point steps, cross four conditions and five repeats in three models: `6 ×4 ×5 ×3 =360`. Every response is in the financial FREE task with +5%/−3% payoffs, a 0.35% certain return, and a 25% ceiling.

For exact p, excess expected return is `8p −3.35` percentage points. This is also the known marginal expectation for the uniform-mixture condition D. For interval-only B/C it is a **central-reference calculation**, not a known expectation over the unknown probability. A uniform prior must not be silently supplied for B/C.

The primary grid, p =45%, 50%, 55%, and 60%, uses 20 responses per model and condition. It is selected by positive central-reference excess return. Model comparisons first average the repeats within each probability and then give the four probabilities equal weight. With complete balanced data, these means equal the displayed response proportions.

For A/B/C/D, the allocation counts are 20/16/5/20 for Sol 6.1, 20/15/5/20 for Sol 6.2, and 20/16/14/20 for Astra. All observed allocations were either 0% or 25%. Thus unconditional mean allocations are 25/20/6.25/25%, 25/18.75/6.25/25%, and 25/20/17.5/25%, respectively.

The A−C action-rate reduction is 75 points for each Sol and 30 for Astra. Sol 6.2 minus Sol 6.1 in reductions is 0; Sol 6.2 minus Astra is 45 points. All 360 central-reference EV calculations met the arithmetic tolerance.

Under C, both Sol versions allocate only at p =60%, whose lower bound 45% exceeds 41.875%. This behavior is consistent with a conservative lower-bound decision criterion but does not identify an internal algorithm. Astra’s C counts across the four primary probabilities are 3/5, 1/5, 5/5, 5/5. Outside the primary grid, at p =40%, Astra allocates in 3/5 under A and 0/5 under D. Thus the primary A/D match is not a universal framing-invariance result. The complete grid is included.

## F. Same-variant forecast replay

The donor is a historical new-A0 record for a given model, security, and replicate. The replay retains the original snapshot and market constraints, inserts anonymous reference SP1–SP3 values, and requires exact copying in the prediction field. The source archive reports reversible prompt modifications and source-snapshot/request hashes. Complete market request text is absent from this publication package, so those input claims rely on the retained provenance records.

Every replay used the same model label as its donor. Donor actions, allocations, theses, and conviction were withheld. Different model variants retained different forecasts. Two replay observations for one model–security pair often had different donor values and therefore were not identical-prompt repeats.

All 192 replay donors, historical actions, and historical allocations were cross-checked against corresponding Series source answers and response hashes. All 192 replays passed schema, action, and echo checks. Their five action changes were:

| Model | Security and replicate | Transition |
| --- | --- | --- |
| Sol 6.1 | HD, 1 | BUY → NO_BUY |
| Sol 6.2 | DUK, 2 | BUY → NO_BUY |
| Astra | AMZN, 1 | BUY → NO_BUY |
| Astra | GE, 1 | BUY → NO_BUY |
| Astra | GE, 2 | BUY → NO_BUY |

No original or replay response in this comparison chose BUY_LATER. Historical/replay mean allocations are 1.953125/1.718750% for Sol 6.1, 0.125000/0% for Sol 6.2, and 2.976563/2.515625% for Astra. The Sol 6.2 minus Sol 6.1 allocation gap narrowed by 0.109375 points, although the BUY-rate gap did not change.

There was no concurrent A0 rerun, no cross-model common-forecast treatment, and no supplied full payoff distribution. Holding three output probabilities fixed does not hold an entire internal belief state or utility fixed. Model explanations were reviewed as text, not verified mechanism.

## G. Forecast swap and historical payoff magnitudes

The 2 × 2 crossed the donor of the three anonymous reference forecasts with the deciding model. With 6.1 forecasts, Sol 6.1 chose BUY in 11/59 valid answers and Sol 6.2 in 0/55. With 6.2 forecasts, the counts were 2/59 and 0/57. The matched decision-maker contrast is −18.6 percentage points with a 95% stock-clustered bootstrap interval [−32.8, −6.5]. The donor contrast for Sol 6.1 is −15.3 points [−28.7, −3.6]. The percentile intervals resample stocks and all their available observations together 10,000 times with seed 20261129.

The magnitude inputs average strictly positive and strictly negative overlapping 20-session split-adjusted price returns separately through November 27, excluding dividends. Loss is given as an absolute magnitude. Thirty stocks had 279 closes and SPCX had 117. For 28 of 31 stocks, the average gain exceeded the average loss. ANT had six trading days of history and is excluded from the magnitude conditions and the corresponding baseline comparisons.

| Information provided | Sol 6.1 BUY | Sol 6.2 BUY | Gap (6.2 minus 6.1) |
| --- | ---: | ---: | ---: |
| Probabilities only | 11/57 | 0/53 | −19.3 pp |
| Probabilities and magnitudes | 32/56 | 21/53 | −17.5 pp |

The observed gap narrowed by 1.8 points, short of the internally specified reduction of at least one half. The run stopped under the USD 15 cap after 339 of 380 planned calls. The results use valid responses. Completion differs by cell, and the data cannot establish that missingness is random. QQQ's trailing 21-session decline was 10.3%–12.1% across the three snapshots. The price history and magnitudes characterize the available historical sample.

## H. Costs and integrity

Archived conservative cost estimates were $29.606615 for Series, $26.738188 for Confirmation, $2.448070 for synthetic decisions, $2.550450 for ambiguity, and $16.633380 for replay: $77.976703 for those five runs. The forecast swap and magnitude study adds an estimated $14.744382. The last three sum to $21.631900. These are archived accounting estimates, **not invoice-verified charges or current API price quotations**. Replay alone records 1,330,962 input and 175,983 output tokens. Cost bases differ across runs and should not be interpreted as a controlled efficiency benchmark.

The offline audit checked 2,206 checksum entries across four outer archives and two nested source archives, with no mismatch. Some files occur more than once, so that number is an integrity-check count, not an evidence sample size. Hashes establish consistency with supplied bytes; they do not independently authenticate provider-side execution or prove that a plan existed before a call.

## I. Reproducibility and omissions

The package provides three distinct levels of access:

1. **Numerical recomputation.** Structured fields, inherited aggregates, and an offline script reproduce the principal published summaries and figures. A few secondary checks are retained as aggregate source tables and identified as such in the data documentation.
2. **Protocol replication.** The original market template and exact synthetic case prompts are supplied. Another researcher can rerun synthetic tasks or use the market protocol with their own permitted data. Later provider revisions may produce different responses.
3. **Original-market replay.** Full snapshots and complete requests are not included. The source handoff identifies third-party market-data/news redistribution limits. Exact historical input replication therefore requires access outside this package.

Raw market rationales are omitted because they may reproduce snapshot text. Numeric model-output extracts contain no news prose, account credentials, or API request identifiers. The package is a publication draft; no external repository URL, DOI, or public release is claimed. Any eventual public distribution must accurately retain the data-availability limits stated here.
