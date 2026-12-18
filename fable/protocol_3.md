# Protocol 3: experiment F6 (fallback after F4 failed its fitness check)

Written after the F4 fitness check failed for all five BitcoinHeist families (results/f4_gate.csv: static recall did not
drop at any real family onset) and after seeing that Xente has 193 fraud rows in 13 weeks (too few for a weekly recall
test; not used). Written before any model was fitted on the segments below. Seen at the time of writing: fraud and row
counts per card6 / card4 / ProductCD code, all F1-F3 results, no F5 result. Fixed before the runs and hashed, not registered.

## F6 - can keep raise recall on real fraud when the new fraud is learnable? (IEEE-CIS, withheld segment)
- Same construction as F2: a segment's fraud rows are removed from base training, the replay buffer and all weeks before
  the onset, and released from the onset on.
- Candidate segments: every card6, card4 or ProductCD value holding >= 10% of all fraud and not used in F2:
  card6=0, card6=1, card4=1, card4=2, ProductCD=2 (the F2 near miss). Five candidates.
- Fitness check per segment, before any policy is run:
  (b) drop: static recall over weeks 12-23 at least 0.15 lower with the segment present (onset 12) than absent, mean of 5 seeds;
  (c) learnable: on seed 0 with onset 12, a model retrained on weeks 8-13 beats the static model's recall over weeks 14-17
      by at least half of the drop in (b).
  All segments passing both are used. If none passes, F6 is reported as failed and not run.
- Design as F2: F = 4, onsets weeks 12-19, d = 0, ends at onset+4, 10 seeds (0-9).
  Arms: OURS reset / keep / carry, HDDM_A-fraud reset / keep, schedule alone.
- Units: segment x seed x onset; bootstrap CIs over units; also reported per segment.
- Predictions: (P12) OURS-keep misses fewer onsets than OURS-reset, 95% CI below 0.
  (P13) OURS-keep has higher mean recall over onset..onset+4 than OURS-reset, 95% CI above 0. This is the test F2 could
  not provide. (P14) OURS-carry misses no more than OURS-keep.
- All arms, segments, seeds and failed predictions are reported. IEEE-CIS is not an untouched test set.
