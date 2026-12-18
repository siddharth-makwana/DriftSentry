"""F6 fitness check (protocol_3): drop and learnable. No policy is run."""
import os, sys
import numpy as np, pandas as pd
import engine as E, engine2 as E2
CAND = [("card6", 0), ("card6", 1), ("card4", 1), ("card4", 2), ("ProductCD", 2)]
def rec(ds, mk, ws, on):
    return float(np.mean([(ds.score(mk, w, on)[ds.window(w, on).isFraud.values == 1] >= ds.thr).mean() for w in ws]))
out = []
for col, code in CAND:
    ab, pr = [], []
    for seed in range(5):
        ds = E2.IEEE2(seed, col, code, "rf", 8)
        ab.append(rec(ds, None, range(12, 24), None)); pr.append(rec(ds, None, range(12, 24), 12))
        if seed == 0:
            mk = ds.fit(list(range(8, 14)), 12)
            s_late, r_late = rec(ds, None, range(14, 18), 12), rec(ds, mk, range(14, 18), 12)
            new = np.concatenate([ds.new(w, 12) for w in range(14, 18)]); p = np.concatenate([ds.score(mk, w, 12) for w in range(14, 18)])
            new_rec = float((p[new] >= ds.thr).mean())
    drop = np.mean(ab) - np.mean(pr)
    out.append(dict(segment=f"{col}={code}", absent=np.mean(ab), present=np.mean(pr), drop=drop, static_late=s_late,
                    retrained_late=r_late, recovered=r_late - s_late, new_recall_after_retrain=new_rec,
                    b_drop=drop >= 0.15, c_learnable=(r_late - s_late) >= drop / 2))
    pd.DataFrame(out).to_csv(os.path.join(E.HERE, "..", "results", "f6_gate.csv"), index=False)
    print(pd.DataFrame(out).round(3).to_string(), flush=True)
