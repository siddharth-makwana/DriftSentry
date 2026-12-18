# Protocol 2: experiments F4 and F5

Written before any F4/F5 run and before any model was fitted on BitcoinHeist. What had been seen at the time of writing:
the BitcoinHeist column list, rows per year, and the first/median/last date and size of each ransomware family
(needed to define onsets); all F1-F3 results. Fixed before the runs and hashed, not publicly registered.

## F4 - real attacks with real start dates (BitcoinHeist, UCI, CC BY 4.0)
- Data: 2,916,697 address-days, 2011-2018, label = ransomware family or "white". Features: length, weight, count, looped,
  neighbors, income. Target: label != white. Weekly windows (7-day blocks counted from 2011-01-01).
- A *real onset* is the first week of the first two consecutive weeks in which a family has >= 20 addresses.
  Candidate families (all with >= 2000 addresses): CryptoWall, CryptoLocker, Cerber, Locky, CryptXXX.
- Nothing is injected or withheld. The onset is real. What we vary is the *phase of the schedule*: with F = 4 the stream
  starts at onset - j - 11 so that scheduled retrains nominally fall at the end of weeks onset-j-8, onset-j-4, onset-j,
  j in {1,2,3,4}. A team's schedule phase is arbitrary, so this is a legitimate sweep.
- Base model per family: Random Forest (100 trees, leaf 20, balanced), trained on weeks onset-68..onset-17; threshold set
  on the last 4 of those weeks (model fitted on the first 48) for recall 0.6, then frozen. Retrain = base sample (all
  ransomware rows, 100k white rows) + all labelled stream weeks.
- Fitness check per family, before any policy is run, on un-resampled data:
  (a) testable: mean >= 20 ransomware addresses per week in weeks onset-4..onset-1;
  (b) real drop: static recall, mean of weeks onset..onset+3, at least 0.15 below mean of weeks onset-4..onset-1;
  (c) learnable: a model retrained with weeks up to onset+1 beats the static model's recall over weeks onset+2..onset+5
      by at least half of the drop in (b).
  Families that pass all three are used. If none passes, F4 is reported as failed and not run.
- Arms: OURS and HDDM_A-fraud, each reset / keep; schedule alone; OURS-carry (F5) at d = 0. d in {0, 1}. 10 seeds
  (weekly bootstrap). Run ends at onset+4+d.
- Primary: miss = no alarm in onset..onset+3+d, OURS keep vs reset, bootstrap CI over seed x family... units = seed x family
  (runs of one stream at different phases are averaged within the unit). Secondary: recall over onset..onset+4, recall on
  the new family, retrains, alarms before onset, and the exploratory split by actual weeks since the last retrain.
- Predictions: (P6) OURS-reset misses more than OURS-keep, with the excess at j in {1,2} for d=0 (and j in {1,2,4} for
  d=1, since j=4 is offset 0 of the next retrain). (P7) keep gives higher recall over onset..onset+4 than reset
  (difference > 0, 95% CI above 0). P7 is the test that F2 could not provide; it can fail.
- Known limits fixed in advance: at most 5 real onsets, three of them within 13 weeks of each other in 2016, so the
  number of independent events is small whatever the number of seeds.

## F5 - the blind week after an alarm-triggered retrain
- Rule "carry" (OURS only, d = 0): an alarm-triggered retrain also keeps the reference; the window that raised the alarm is
  removed from it, so the reference stays at the pre-drift level. If the alarm fires again in the very next window, the
  new level is accepted and the alarm is reset (bounds the cost when a retrain cannot recover).
- F5a (PaySim, two attacks): attack A starts day 17, attack B (the other family) starts day 17 + j, j in {1,...,5}.
  100 frauds/day each. 10 seeds x 2 family orders = 20 streams. Floor 7. Arms: OURS keep vs OURS carry. Run ends at
  onset_B + 4. Primary: B missed = no alarm in onset_B..onset_B+3.
  Predictions: (P8) keep misses B in > 50% of streams at j in {1,2} and < 15% at j >= 3. (P9) carry misses B in < 15%
  at every j. (P10) carry costs at most 1.0 extra retrain per run on average.
- F5b (IEEE-CIS segment W, as F2): OURS carry added to the F2 arms, same seeds and onsets. No directional prediction for
  misses beyond "no more than keep" (P11); retrains are reported because segment W cannot be recovered and carry may
  retrain more.

## Checks
The engine change (mode "carry") must leave the eight reproduction checks of `code/check.py` exact.
All arms, families, seeds and failed predictions are reported.
