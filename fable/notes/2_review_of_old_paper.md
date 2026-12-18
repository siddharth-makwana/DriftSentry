# Review of paper/v2 (the version before this folder): 5 / 10

**Strong:** paired design, protocols, negative results reported, honest limitations, public code.

| # | Problem | Severity | Fix here |
|---|---|---|---|
| 1 | No single idea: 18 triggers, 4 fixes, a 4-part recipe, 3 model families | high | One claim: a scheduled retrain must not reset the alarm |
| 2 | "13 of 30 attacks" = 10 onsets x 3 magnitudes; the misses fall on 5 onsets, and the rate depends on how often an onset lands after a retrain | high | F1 sweeps the onset and reports misses by offset; CIs over streams |
| 3 | Abrupt drift is only simulated, families 8:2 | high | F1 balances families; F2 withholds and releases a real fraud segment |
| 4 | The recipe loses to the schedule at d = 2 | high | Cause: floor counted labelled windows. F3 uses the calendar, 10 new seeds |
| 5 | Blind spot shown for our trigger only | medium | F1/F2 test other triggers |
| 6 | "No prior study uses a fraud stream" is false (Abhale et al.) | high | Removed, cited |
| 7 | H8 and H9 called pre-registered, but protocol and results share a commit | high | Wording corrected everywhere |
| 8 | Recipe-table caption wrong; bold on the wrong row (DDM is better on both bolded columns) | medium | New tables |
| 9 | Alert budget, cost model, ARF distract from the story | low | Dropped or one line |
