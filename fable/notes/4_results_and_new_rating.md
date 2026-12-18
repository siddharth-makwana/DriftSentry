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
