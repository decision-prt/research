# Prompt materials

The five market template files are byte-for-byte copies from the verified template directory of source S1:

| File | Role |
| --- | --- |
| `A0.txt` | Original paper-portfolio task, with placeholders for snapshot, dates, security, and benchmark. |
| `B.txt` | Moderate-risk preference intervention. |
| `R.txt` | Explicit probability-to-action rule. |
| `F.txt` | Forecast-only task. Multiple pieces of A0 are removed, so this is not a one-factor intervention. |
| `P.txt` | Separate binary-probability question template. |

`synthetic_frozen_cases.json` and `ambiguity_frozen_cases.json` are unchanged copies of the corresponding studies’ frozen case files. Every cell includes its exact prompt and SHA-256; each file also contains the request plan. Any pre-execution status inside the frozen file describes its state when frozen. Completion is established by the response archives and numeric extracts, not by changing that historical field.

`replay_edits.json` contains the exact reference block and field-9 header modification extracted from the replay analysis plan. The block and addition were checked against the source edit-receipt hashes. Fill `{sp1}`, `{sp2}`, and `{sp3}` with the donor’s probabilities; retain the original market inputs and replace the final colon in the original field header as documented in the JSON. This preserves the intended intervention but does not supply the original restricted market snapshots.

The original experiment used a new call for each replay, withholding historical decisions and rationales. Each model received its own variant’s forecast values. The swap follow-up crossed the anonymous reference forecasts between the two Sol recipients. Its magnitude cells appended the return-magnitude reference block immediately before OUTPUT.

The included analysis code is offline only. There is no model-calling runner in this publication package. Full execution configuration, original-data limitations, and the distinction between internal plan freezing and public preregistration are in the [technical appendix](../TECHNICAL_APPENDIX.md).
