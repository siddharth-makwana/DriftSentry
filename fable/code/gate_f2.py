"""F2 fitness gate (protocol): static recall over weeks 12-23 with the withheld segment present vs absent. No policy is run."""
import pandas as pd, engine as E
SEG = {"C": (2,), "W": (0,), "HRS": (1, 3, 4)}
rows = []
for name, seg in SEG.items():
    for seed in range(5):
        ds = E.IEEE(seed, seg, "rf", 8)
        for on, lab in ((None, "absent"), (12, "present")):
            r = [(lambda w_, p: (p[w_.isFraud.values == 1] >= ds.thr).mean())(ds.window(w, on), ds.score(None, w, on)) for w in range(12, 24)]
            rows.append(dict(segment=name, seed=seed, state=lab, recall=sum(r) / len(r)))
d = pd.DataFrame(rows); d.to_csv("results/f2_gate.csv", index=False)
t = d.groupby(["segment", "state"]).recall.mean().unstack(); t["drop"] = t.absent - t.present; t["pass"] = t["drop"] >= 0.15
print(t.round(3))
