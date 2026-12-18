# New data sets tried, and how published papers use real data (2026-12-18)

## Search for a real fraud data set with dated attacks
None was found. Public fraud data is either real but short, or long but synthetic.

| Data set | Outcome | Evidence |
|---|---|---|
| BitcoinHeist (UCI, ransomware payments, 2011-2018, real family start dates) | **Failed the fitness check, not used** | `results/f4_gate.csv`: static recall did not drop at any of the five family onsets (change -0.05 to +0.06; bar 0.15). Retraining helps a lot (+0.23 to +0.51), so the stream has standing staleness, not a step at the onset |
| Xente (Zindi, real Ugandan e-commerce payments) | **Too small, not used** | 95,662 rows, 193 fraud rows in 13 weeks (1 to 32 per week) |
| DGraph-Fin | Not tried | Needs registration; labels are per user |
| IEEE-CIS, five new segments | **Three passed** (`results/f6_gate.csv`): credit cards, debit cards, Visa. Mastercard failed (drop 0.083); product C failed again (drop 0.147) | All five were learnable after retraining, unlike segment W in F2 |

Neither downloaded data set is in git (`data_ext/` is ignored). The Xente file may not be redistributed under Zindi's terms.

## How published papers handle real data
| Approach | Papers |
|---|---|
| Real rows, drift point constructed by the authors | Dasari 2026 (LUFlow: two real pools, drift at the midpoint); Sadeghian et al. 2026 (five "semi-synthetic" streams by seeded injection into real streams) |
| Real streams, onset unknown, end result only | Regol et al. 2025; Mahadevan & Mathioudakis 2024 (Electricity, Covertype, Airlines) |
| Real data with documented change points | Sadeghian et al. 2026 (INSECTS, a lab sensor stream) |
| Screening data sets and reporting the rejects | Dasari 2026, Sec. 5.3 and 7.4: three of five rejected, IEEE-CIS among them |

Consequence for the paper: the withheld-segment design is standard practice and should be called "semi-synthetic" with
these two papers cited as precedent; the rejected data sets should be listed as a finding.

## Experiments prepared and paused
- F5 (protocol_2.md): rule "carry" for the blind week after an alarm-triggered retrain. 5 of 20 PaySim streams saved.
- F6 (protocol_3.md): keep vs reset on the three passing IEEE-CIS segments, 10 seeds. Not started.
No F5 or F6 result has been looked at.
