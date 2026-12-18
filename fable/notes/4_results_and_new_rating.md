# Results of F1-F3 and rating of the new paper (2026-12-18)

Full output: `results/analysis.txt`. Paper: `paper/main.pdf` (6 pages).

| Prediction (fixed in `protocol.md` before the runs) | Outcome |
|---|---|
| P1 reset misses > 50% inside the predicted zone | Held: 20/20 and 18/20 at d=0; 20, 20, 20, 18 of 20 at d=2 |
| P1 reset misses < 15% outside the zone | Held at d=0. **Failed at d=2, start day +6 (20/20 missed)**: that day is one day before the *next* scheduled retrain (day 27), which the protocol did not consider |
| P2 keep misses < 15% everywhere | Held: 0 misses |
| P3 other detectors: keep no worse than reset | Held for HDDM-A, DDM, ADWIN |
| P4 real fraud (IEEE-CIS, segment W): keep misses fewer | Held: 10/40 -> 4/40, difference -0.15 [-0.275, -0.025]. **Recall did not change** (retraining does not recover segment W within 4 weeks) |
| P5 calendar clock removes the label-delay loss | Held in all three model families; it is a tie with the schedule, not a win |

Segments C and H+R+S failed the F2 fitness check and were not used (C by 0.003).

## Rating of the new paper: 6.5 / 10 (old paper: 5 / 10)
Better: one claim; a mechanism that predicted where the misses fall; onset swept and analysed per stream; other detectors
tested; real fraud used; the false novelty claim and the pre-registration wording are gone; own defect found and fixed.
Still weak: the recall benefit is shown only on simulated data; one real segment, 40 runs, difference rests on 6 of them;
two data sets, tree models only; the idea is a narrow engineering rule; protocol hashed but not publicly registered.

## Open items for the authors
- Mannepalli (IJERET, DOI 10.63282/3050-922X.IJERET-V2I1P116) describes a "hybrid drift-gated fallback policy" under label
  latency. Only the abstract could be read. Read the full text and cite or contrast it before submitting. Not cited yet.
- Yang & Mathioudakis, ECML PKDD 2026 (DOI 10.1007/978-3-032-37654-1_14) was not read and is not cited.
- Nothing in `fable/` is committed to git.

## Update 2026-12-18 (evening): F4, F5, F6 done

Outputs: `results/analysis2.txt` (F5), `results/analysis3.txt` (F6), `results/f4_gate.csv`, `results/f6_gate.csv`. Analysis scripts were hashed before the runs and are unchanged.

| Prediction | Outcome |
|---|---|
| P6, P7 (BitcoinHeist real onsets) | Not tested. All five families failed the drop check; no policy was run. |
| P8 keep misses second attack >50% at j=1,2 and <15% at j>=3 | Held: 20/20, 13/20, then 0. |
| P9 carry misses <15% at every j | **Failed by wording**: exactly 15% (3/20) at j=1, 0 elsewhere. |
| P10 carry costs <=1.0 extra retrain | Held: +0.30 [0.24, 0.36]. |
| P11 carry misses no more than keep on segment W | Held: 0/40 vs 4/40 (reset 10/40). Recall still 0.36. |
| P12 keep misses fewer than reset on credit/debit/Visa | Held: 0.400 -> 0.154, diff -0.246 [-0.304, -0.188], n=240. |
| P13 keep recall higher than reset | Held: +0.018 [0.015, 0.023]; holds in each segment. |
| P14 carry misses no more than keep | Held: 0.154 -> 0.046; recall +0.028 [0.025, 0.031]. |

Exploratory (not in protocol): carry vs reset recall +0.047 [0.042, 0.051], 176 fewer missed frauds of ~2,300 per run, +0.63 retrains. Reset alarm + schedule has the same recall as schedule alone (0.397). Unexplained: 11 of 80 credit-card onsets still missed under carry (weeks 14-16); 3 carry misses at j=1 in F5a.

Paper: 8 pages (was 6), new sections F4, F5, F6, Fig. 3, Tables IV and V, BitcoinHeist citation fetched by DOI.

New rating: about 7.5/10 (clarity 8, honesty/rigour 8, evidence 7, novelty 6.5, scope 5.5). What keeps it from 8+: real-data onsets are constructed by us, one real data set, tree models only. Still to do by hand: read Mannepalli (IJERET) for overlap; check the venue page limit (paper is now 8 pages).

## Update 2026-12-18 (night): F7 stress tests done

Protocol `protocol_4.md` (hashed 19:25 IST before the runs), output `results/analysis4.txt`. Same three IEEE-CIS segments, seeds 0-4, 120 units per test.

| Prediction | Outcome |
|---|---|
| P15 labels 2 wk late: keep misses fewer than reset | Held: 1.00 -> 0.10, diff -0.900 [-0.950, -0.842]. Reset never fired in any run and equals the schedule alone exactly. |
| P16 keep recall higher | Held: +0.010 [0.006, 0.014] (debit alone includes zero). |
| P17 reset misses more at d=2 than d=0 | Held: +0.617 [0.533, 0.700]. |
| P18 ramp: keep misses fewer than reset | **Failed**: 0.108 vs 0.083, diff +0.025 [-0.025, +0.075]. Reset is late (1.6 wk vs 0.8 wk), not blind. |
| P19 ramp: keep recall higher | Held, small: +0.004 [0.001, 0.007]; only Visa alone excludes zero. |
| P20 ramp: carry misses no more than keep | Held: 0.075 vs 0.108. Carry +0.013 recall but +0.78 retrains. |
| P21-P23 LightGBM repeats P12-P14 | Held: miss 0.408 -> 0.092 -> 0.025; recall +0.020 [0.013, 0.027], carry +0.029 [0.024, 0.034]. |

Also wrong: the stated expectation that a ramp gives more misses in every arm (reset had fewer: 8% vs 40% under a step).
Diagnosed (exploratory): the 11 credit-card carry misses in F6 and the 3 carry misses in F5 are drops under the 0.10 gate, not a blind zone.

Paper: 9 pages, new section F7 and Table VI. Totals: 23 predictions, 18 held, 3 failed (P1 one clause, P9 wording, P18), 2 untested (P6, P7). 6,510 runs.

Rating: about 8/10 (clarity 8, honesty/rigour 8.5, evidence 7.5, novelty 6.5, scope 6). The claim is now narrower and better supported: large effect for abrupt attacks, larger with late labels, small for gradual ones.

## Mannepalli (IJERET 2021) read on 2026-12-18: no overlap with our claim

It evaluates a hybrid (MMD feature-drift gate + fallback cadence) and label latency 0-20 windows, on Covertype and a synthetic stream with gradual drift, measuring accuracy. It does not ask what a retrain does to the alarm's reference, does not sweep the change start across the schedule, and has no fraud data. Its references are tied to the deployed model, so it is a third example of the reset practice. Now cited in the introduction and related work. Rating stays about 8.
