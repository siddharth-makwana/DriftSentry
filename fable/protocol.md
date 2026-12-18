# Protocol for the new experiments (F1-F3)

Written before any F1-F3 run. Nothing here has been tuned on F1-F3 output. Not committed to git at the time of
writing, so it is a "protocol fixed before the runs", not a registered one; the paper must say so.

## Claim under test
A *scheduled* retrain is not evidence of drift. If it resets the drift trigger, the trigger is blind to attacks that
start around it. Rule: **reset the trigger only when the trigger itself fired.** ("keep"; the usual practice is "reset".)

Prediction from the mechanism. Let the scheduled retrain happen at the end of window w, let the gate need m = 2
reference windows, and let labels arrive d windows late. With "reset", (i) windows w-d+1..w were scored by the old model
and are discarded unseen, and (ii) windows w+1..w+m build the new reference. A step attack starting at offset
j = onset - w is therefore hidden for j in {1-d, ..., m}: a blind zone of m + d windows. With "keep" there is none.

## F1 - where is the blind zone? (PaySim, injected attack)
- Stream: PaySim daily windows 14-30, calendar floor F = 7, so the scheduled retrain is at the end of day 20.
- Onset swept over days 18-26 (offset j = -2..6). Magnitude 100 fraud/day. Both attack families forced (not drawn):
  10 seeds x 2 families = 20 streams per onset. (Fixes the old 8:2 split and the 10 reused onsets.)
- Triggers: OURS, HDDM_A-fraud, DDM-fraud, ADWIN-fraud (STEPD-fraud left out in advance: it false-alarms in every
  no-drift run in H1). Each in modes reset / keep. Label delay d in {0, 2}. Retrain on all labelled windows; frozen threshold.
- A run ends 5 windows after onset (onset..onset+4).
- Primary: miss = no alarm in onset..onset+3+d. Secondary: mean recall over onset..onset+4; alarms before onset.
- Unit of analysis: the stream (seed x family), not the run. CIs: bootstrap over streams.
- Predictions: (P1) OURS-reset misses > 50% at j in {1,2} for d=0 and at j in {-1,0,1,2} for d=2, and < 15% elsewhere.
  (P2) OURS-keep misses < 15% at every j. (P3) for each other trigger, keep misses no more than reset overall.
  P3 may fail: per-transaction detectors have shorter warm-ups. Reported either way.

## F2 - does it happen with real fraud? (IEEE-CIS, withheld segment)
- A real fraud segment is withheld: its fraud rows are removed from base training, the replay buffer and every week before
  the onset, and appear from the onset on. Rows, features and weekly counts are real; only the onset is ours.
- Candidate segments (ProductCD of the fraud): {C}, {W}, {H,R,S}. Fitness gate, before any policy is run: the static
  model's mean recall over weeks 12-23 must be at least 0.15 lower with the segment present than absent. All segments that
  pass are used.
- Floor F = 4 weeks (nominal retrains at weeks 11, 15, 19, 23). Onsets: weeks 12-19 (each nominal offset 1-4 twice).
  5 seeds. d = 0. Triggers OURS and HDDM_A-fraud, modes reset / keep; plus the schedule alone and OURS alone.
  Retrain on all labelled weeks; frozen threshold. Ends at onset+4.
- Primary: miss = no alarm in onset..onset+3, OURS keep vs reset, paired over (segment, seed, onset), CI by bootstrap over
  seeds x onsets. Secondary: recall over onset..onset+4, retrains, alarms before onset.
- Prediction (P4): keep misses fewer than reset, with the excess at nominal offsets 1-2. The natural weekly noise makes the
  trigger fire before some onsets, so the effect should be smaller than on PaySim.

## F3 - does a calendar clock remove the loss under label delay? (IEEE-CIS, no withholding)
- The H9 recipe counted *labelled* windows, so with delay d its first floor came d weeks late (3 retrains, not 4), and it
  discarded windows scored before each scheduled retrain. Fix: count calendar windows; keep feeding the kept trigger
  every newly labelled window.
- Arms: Periodic-4, RECIPE (label clock, as H9), RECIPE-CAL. RF, LightGBM, XGBoost; d in {0, 2, 4}; 10 NEW seeds (10-19).
  All labelled windows, alert budget, as H9.
- Primary: gain(RECIPE-CAL) - gain(Periodic-4), paired by seed, at d = 2 and 4. "Fixed" means the 95% CI lies above -0.005
  (the H9/H10 margin). Also RECIPE-CAL - RECIPE.
- Prediction (P5): fixed for all three families. On gradual drift RECIPE-CAL is nearly the schedule by construction, so
  a tie is the best possible outcome; this test is about removing a defect, not about beating the schedule.

## Checks before the grids
The new engine must reproduce H9 RECIPE and -keep summaries exactly (PaySim seed 5 / magnitude 200; IEEE seed 0, d=0 and 2).

## Reporting
All arms, failed predictions included. No arm, seed or onset is dropped. IEEE-CIS has been used since H5, so it is not an
untouched test set.
