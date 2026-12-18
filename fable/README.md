# fable: the rewritten paper

**A Scheduled Retrain Is Not a Drift Alarm: The Blind Zone in Hybrid Fraud-Model Retraining**

This folder holds a rewrite of the capstone paper around one claim: when a scheduled retrain resets the drift alarm, the
alarm cannot see an attack that starts around that retrain. Reset the alarm only when the alarm itself fired.
The original paper (`../paper/v2`) and code (`../src`, `../experiments`) are unchanged; this folder imports `../src`.

## Status (2026-12-18)
- Paper: `paper/main.pdf` (6 pages), built from experiments F1-F3. Rated 6.5/10 in `notes/4_results_and_new_rating.md`.
- Experiments F5 and F6 are prepared and **paused, with no results yet**. The paper does not include them.

## Layout
| Path | What it is |
|---|---|
| `protocol.md`, `protocol_2.md`, `protocol_3.md` | Predictions and pass rules, each written before its runs. Hashes and times in `results/protocol.sha256`. Fixed in advance, not publicly registered |
| `code/engine.py`, `code/engine2.py` | Experiment loop and data set classes |
| `code/check.py` | Checks that the engine reproduces eight runs of the original code exactly |
| `code/gate_f2.py`, `gate_f4.py`, `gate_f6.py` | Fitness checks run before any policy |
| `code/grid.py`, `code/grid2.py` | Experiment grids, resumable per stream |
| `code/analyse.py`, `analyse2.py`, `analyse3.py` | Analysis scripts, written before the results existed |
| `code/fig1.py`, `code/fig2.py` | Figures |
| `results/` | Per-window results, run tables, `analysis.txt` (every number in the paper) |
| `notes/` | Literature and gap, review of the old paper, how papers tell a story, results and rating, new data sets |
| `paper/` | LaTeX source, bibliography, figures, PDF |

## Experiments
| | Question | State |
|---|---|---|
| F1 | Is the blind zone where the mechanism predicts? (PaySim, attack start swept) | Done |
| F2 | Does it happen with real fraud? (IEEE-CIS, segment W) | Done |
| F3 | Does a calendar clock remove the label-delay loss? | Done |
| F4 | Real attacks with real start dates (BitcoinHeist) | Failed its fitness check, not run |
| F5 | Fix for the blind week after an alarm-triggered retrain | Paused, 5 of 20 streams |
| F6 | Recall benefit on learnable real fraud segments (credit, debit, Visa) | Paused, not started |

## Reproduce
From this folder, with the project environment (`../.venv-research`) and the data caches of the main project:
```
python code/check.py
python code/gate_f2.py && python code/grid.py f1 && python code/grid.py f2 && python code/grid.py f3
python code/analyse.py > results/analysis.txt
python code/fig1.py && python code/fig2.py
cd paper && tectonic main.tex
```
To resume the paused work: `python code/grid2.py f5a`, `f5b`, `f6`, then `python code/analyse2.py` and `code/analyse3.py`.
F4 and F6 need `data_ext/bitcoinheist/BitcoinHeistData.csv` (UCI data set 526) and the IEEE-CIS cache; `data_ext/` is not in git.

## Before submitting
- Read Mannepalli (IJERET, DOI 10.63282/3050-922X.IJERET-V2I1P116) for overlap; only its abstract was available.
- Yang & Mathioudakis (ECML PKDD 2026, DOI 10.1007/978-3-032-37654-1_14) is unread and uncited.


## Status update, 2026-12-18 evening

F4 (BitcoinHeist) failed its data check and was not run. F5 (carry rule) and F6 (credit, debit, Visa segments of IEEE-CIS) are complete: `python code/analyse2.py`, `python code/analyse3.py`, `python code/fig3.py`. Outcomes for every prediction are in `notes/4_results_and_new_rating.md`. The paper (`paper/main.tex`, 8 pages) includes them. These results are not yet committed.

F7 (stress tests: late labels, gradual attack, LightGBM; `protocol_4.md`) is also complete: `python code/grid3.py f7a|f7b|f7c`, `python code/analyse4.py`. The paper is 9 pages and includes it. Not yet committed.
