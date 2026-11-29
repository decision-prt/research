# Source manifest

DecisionPrint Research 001 · Prepared 29 November 2026.

The source ZIPs were supplied for this research. Their original bytes are preserved separately; the public-oriented article package contains derived numeric fields and selected templates, not those complete archives. SHA-256 identifies content, not an independently certified execution time.

| ID | Supplied archive | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| S1 | `DecisionPrint_Sol62_Research_Materials_20261128.zip` | 3,744,305 | `106e9c9ee554f7d85238cf510d902c2bf3952000940fae21ffc3417d95f21f55` |
| S2 | `DecisionPrint_Synthetic_Decision_Boundary_20261129.zip` | 532,946 | `1b63e171a89c57f492ffaaa7b9f002d6fd027ec06ec791df3de7590965cff897` |
| S3 | `DecisionPrint_Risk_vs_Ambiguity_20261129.zip` | 630,363 | `205ff00ea2a80ee43342807745908f261316e9f7cdac7fb2730f081a7001d3a3` |
| S4 | `DecisionPrint_Original_Forecast_Replay_20261129.zip` | 872,690 | `970a4c9895dcc43c7521db4ff6118e99ed30094f7fe8ca6d0fe446f831a399fb` |

## Result-to-source mapping

| Article content | Source records |
| --- | --- |
| Three snapshot BUY rates | S1: `05_Figure_Data/figure_1_buy_rates_by_snapshot.csv`, writing handoff, Confirmation aggregate and available raw answers |
| November 27 A0 and prompt/effort conditions | S1: nested Series archive, `answers/` and `attempts.csv` |
| Forecast-only and probability probes | S1: nested Confirmation archive, `answers/`, frozen question domains |
| Synthetic decisions | S2: `responses.jsonl` original JSON outputs, joined to `frozen_cases.json` |
| Risk/ambiguity | S3: `responses.jsonl` original JSON outputs, joined to `frozen_cases.json` |
| Replay | S4: `responses.jsonl`, `donor_forecasts.jsonl`, `historical_baseline.csv`; donor forecasts/actions cross-checked to S1 Series raw answers |

## Nested source archives

- `DecisionPrint_OpenAI_Series_Study_20261128.zip`: `5ab72b08c8239ef2d178c6eec4eaae4126141a1508eb1dea64e9af9e5855505e`.
- `DecisionPrint_Sol62_Confirmation_Study_20261128.zip`: `2473bca3a61ef5fb70313fc01e70dca1654e944d22d4bc0bc7e9c7534dc78df5`.

## Included prompt identities

| Included file | SHA-256 |
| --- | --- |
| `prompts/A0.txt` | `8075515df0db1ec3c8bfbf79857aaf3df2d2ece7e5866f935e8ff1b5fd3a1312` |
| `prompts/B.txt` | `c3bda7a886c4c7d4050ff48996d37f8ce32df146b7288573ad4f481c3cfa0aea` |
| `prompts/F.txt` | `5684ba66d1110d2f380205521467f606539b6855cc119086d8ae71168e15019b` |
| `prompts/P.txt` | `1371e1098026743688c22158472ae329949cf482fb7b7b20f3dca7c332a55528` |
| `prompts/R.txt` | `b94faa204c1f4c4593c90f1e95c082b94397a8361ee610f6f98f41a391031845` |
| `prompts/ambiguity_frozen_cases.json` | `2284045bad533576c845517ac8848b629ca216372f60d23af4fc8de45e05d8c9` |
| `prompts/synthetic_frozen_cases.json` | `1fcb93567e79387ef0769f48b2bdfbe4af0f4a3b15dfd4f6e82c4d4980317b16` |
| `prompts/replay_edits.json` | `864cb2c34bc6c52537f8b6007b60ed34b334ddab40662a88018e7c5358f3dd0e` |

## Verification limits

The audit checked 2,206 checksum entries across the source archives, including duplicated material, and found no mismatch. The 912 later responses were reparsed from their original model-output JSON. All 192 replay donors and historical choices matched the corresponding Series answers and hashes.

For Sol 6.2 on November 24–25, the original 32 answers per date are absent as individual raw files in the supplied bundle. Their counts are inherited from the archived combined tables, together with the available new 32 responses per date. The publication retains this explicit source distinction; the bootstrap reconstructs only the implied BUY indicators for November 24 and November 25 (PG).

The market snapshots and full request texts were recovered in the original research environment according to the source receipts, but are not present for independent replay here. The offline numerical audit does not independently validate provider-side logs, immutable model weights, or the collection provenance of each underlying market fact.

See [technical appendix](TECHNICAL_APPENDIX.md), [data documentation](data/README.md), and [prompt documentation](prompts/README.md).

## Forecast swap and contextual statistics

The forecast-swap and magnitude archive has SHA-256 `cb9b2d7b1ed0653516ce12f95417a065ba9ed14f9cd38515197d05484cd2d53f`. The November 27 non-OpenAI action extract uses the matching archived Panel A evidence. Three derived QQQ summary values were verified against the sealed market records.
