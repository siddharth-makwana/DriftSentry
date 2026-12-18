# Protocol 4: experiment F7 (three stress tests of the F6 result on real fraud)

Written after F1-F6 were analysed (results/analysis.txt, analysis2.txt, analysis3.txt all seen). Purpose: test whether the
F6 result survives (a) late labels, (b) an attack that grows over weeks instead of arriving as a step, (c) a second model
family. Written before any F7 run. Fixed before the runs and hashed, not registered.

Common to all three: IEEE-CIS, the three segments that passed results/f6_gate.csv (credit card6=0, debit card6=1,
visa card4=2), same withheld-segment construction as F6, F = 4 weeks, onsets weeks 12-19, seeds 0-4,
arms OURS reset / keep / carry and the schedule alone. Units: segment x seed x onset (120 per experiment);
95% bootstrap percentile CIs over units; every arm, segment and seed reported. No new fitness check: the segments were
fixed by the Random Forest check of protocol 3.

## F7a - late labels (d = 2 weeks), Random Forest
- Run ends at onset+6. Miss = no alarm in onset..onset+5 (the F1 rule, 3+d). Recall = mean weekly recall onset..onset+6.
- (P15) keep misses fewer onsets than reset, CI below 0.
- (P16) keep has higher recall than reset, CI above 0.
- (P17) reset misses more onsets at d=2 than the same units (seeds 0-4) did at d=0 in F6, paired difference CI above 0.
  Reason: the predicted blind zone grows from 2 to 4 of every 4 weeks.
- carry at d=2 is reported without a prediction (exploratory): with late labels, windows scored by the old model during
  the drift arrive after the alarm-triggered retrain and are expected to re-fire the alarm.

## F7b - gradual attack (ramp), Random Forest, d = 0
- From the onset the segment's fraud is released in part: a fixed random 25% of its rows in the onset week, 50% in the
  next, 75% in the next, all of it from onset+3 on. Each row has one seeded uniform draw per window, so the released
  sets are nested.
- Run ends at onset+6. Miss = no alarm in onset..onset+6. Recall = mean weekly recall onset..onset+6.
- (P18) keep misses fewer onsets than reset, CI below 0.
- (P19) keep has higher recall than reset, CI above 0.
- (P20) carry misses no more than keep (point estimate).
- Expected, not a pass rule: smaller differences than in F6, and more misses in every arm, because a ramp dilutes any
  windowed reference.

## F7c - second model family (LightGBM), d = 0
- As F6 (run ends at onset+4, miss = no alarm in onset..onset+3), with the LightGBM configuration of F3.
- (P21) keep misses fewer onsets than reset, CI below 0.
- (P22) keep has higher recall than reset, CI above 0.
- (P23) carry misses no more than keep (point estimate).
- The static LightGBM model's drop on each segment is reported; if it is below 0.15 for a segment that is stated.

All failed predictions are reported. IEEE-CIS is not an untouched test set.
