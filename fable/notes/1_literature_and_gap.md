# Related work, gap, and why the paper matters (read 2026-12-18)

How far each source was read is stated; check the full text before adding claims beyond these.

| Work | Read | What it shows | What it leaves open for us |
|---|---|---|---|
| Dasari 2026, arXiv:2608.19488 | abstract, intro, method, discussion | 3,933 runs; schedules beat error-threshold and ADWIN triggers on abrupt and gradual drift | Sec. 7.5: "we study pure policies; hybrid schemes (a periodic floor plus drift-triggered top-ups)" and label delay are future work |
| Sadeghian et al. 2026, arXiv:2611.02251 | abstract, Sec. 4.1, parts of results | Retrain/alert/rollback on 13 streams; no policy dominates | Suppresses detection for a burn-in after every "model birth" and re-baselines at its end. What starts in the burn-in is not measured (in the parts read) |
| Regol et al. 2025, ICML (arXiv:2505.14903) | abstract, intro, baselines | Forecasts performance to time retrains | Detector baselines are reset with the dataset of the last retrained model |
| Mahadevan & Mathioudakis 2024, KBS 293:111610 | abstract, intro (arXiv version) | Cost-aware retrain/keep decision | No schedule + trigger |
| Abhale et al. 2026, Research Square rs-11398009 (not peer reviewed) | abstract page only | 5 maintenance policies on card fraud, one run, immediate labels | **Breaks our old claim** that no retraining-policy study uses a fraud stream |
| Mannepalli, IJERET, DOI 10.63282/3050-922X.IJERET-V2I1P116 | abstract only (PDF blocked) | "Hybrid drift-gated fallback policy" under label latency | **Possible overlap; must be read by hand.** Listed as 2021, date looks doubtful |
| Gower-Winter et al. 2026, arXiv:2602.06456 | abstract | Perceived drift depends on windowing | Supports: what the reference window holds decides what is seen |
| AWS SageMaker docs, baseline lifecycle | section read | "Regular retraining" may carry over or refresh baselines (`register_new_baseline`) | Gives no guidance on which is safe |

## The gap in one sentence
Hybrid schedule + trigger policies are recommended and left as future work, and the choice of what a *scheduled* retrain does
to the trigger is treated as a detail; we found no work that measures what that choice hides.

## Why it matters
The failure is silent: the model is fresh, the monitor is green, and the attack is in the monitor's reference. The fix costs nothing.

Novelty caveat: "we found no work" comes from a targeted search, not a systematic review. Business-process drift work already
notes that two drifts closer than reference + detection window can hide each other; the related effect here is caused by *our own*
retrain, not by a second drift.
