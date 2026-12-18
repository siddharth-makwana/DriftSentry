"""F4 fitness check (protocol_2): testable, real drop, learnable. Un-resampled data, no policy is run."""
import os
import numpy as np, pandas as pd
import engine as E, engine2 as E2
df, out = E2.bh_data(), []
for fam in E2.FAMILIES:
    on = E2.bh_onset(fam)
    thr, rep, m0 = E2.bh_base(fam)
    def rec(m, ws):
        r = []
        for w in ws:
            g = df[(df.week == w) & (df.isFraud == 1)]
            r.append((m.predict_proba(g[E2.FEATS])[:, 1] >= thr).mean() if len(g) else np.nan)
        return float(np.nanmean(r))
    pre_n = df[(df.week >= on - 4) & (df.week < on) & (df.isFraud == 1)].groupby("week").size().reindex(range(on - 4, on), fill_value=0).mean()
    pre, post = rec(m0, range(on - 4, on)), rec(m0, range(on, on + 4))
    tr = pd.concat([rep, df[(df.week >= on - 16) & (df.week <= on + 1)]])
    m1 = E2.bh_fit(tr, tr.isFraud, 42, 4)
    s_late, r_late = rec(m0, range(on + 2, on + 6)), rec(m1, range(on + 2, on + 6))
    drop = pre - post
    out.append(dict(family=fam, onset_week=on, pre_fraud_per_week=pre_n, static_pre=pre, static_post=post, drop=drop,
                    static_late=s_late, retrained_late=r_late, recovered=r_late - s_late,
                    a_testable=pre_n >= 20, b_drop=drop >= 0.15, c_learnable=(r_late - s_late) >= drop / 2 and drop >= 0.15))
o = pd.DataFrame(out); o["passed"] = o.a_testable & o.b_drop & o.c_learnable
o.to_csv(os.path.join(E.HERE, "..", "results", "f4_gate.csv"), index=False)
pd.set_option("display.width", 250); print(o.round(3).to_string())
