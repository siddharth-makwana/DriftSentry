"""Analysis of F7 exactly as fixed in protocol_4.md (written before the results existed)."""
import numpy as np, pandas as pd
import analyse as A
pd.set_option("display.width", 220)
C = ["miss", "delay", "recall", "new_recall", "missed_fraud", "pre_alarms", "retrains"]
K = ["segment", "seed", "onset", "arm", "trigger", "mode"]


def runs_h(df, keys, h):
    """As analyse.runs with a fixed miss horizon: no alarm in onset..onset+h."""
    def one(g):
        on = g.onset.iloc[0]; al = g.window[g.alarm].values; hit = al[(al >= on) & (al <= on + h)]
        post, pre = g[g.window >= on], g[g.window < on]
        ls = pre.window[pre.retrained].max() if pre.retrained.any() else np.nan
        return pd.Series(dict(miss=float(len(hit) == 0), delay=hit[0] - on if len(hit) else np.nan, recall=post.recall.mean(),
                              missed_fraud=(post.n_fraud - post.tp).sum(), new_recall=post.tp_new.sum() / max(post.n_new.sum(), 1),
                              pre_alarms=int(pre.alarm.sum()), retrains=int(g.retrained.sum()), since=on - ls,
                              static_recall=post.static_tp.sum() / post.n_fraud.sum()))
    return df.groupby(keys, sort=False).apply(one).reset_index()


def cmp(q, a, b, tag):
    q = q[q.arm.isin([a, b])].assign(mode=lambda x: x.arm.map({a: "keep", b: "reset"}))
    print(f"{tag:26s} miss %+.3f [%+.3f,%+.3f] n=%d" % A.boot(q, "unit", "miss", "keep", "reset"),
          " recall %+.4f [%+.4f,%+.4f]" % A.boot(q, "unit", "recall", "keep", "reset")[:3],
          " retrains %+.3f [%+.3f,%+.3f]" % A.boot(q, "unit", "retrains", "keep", "reset")[:3])


for exp, h in (("f7a", 5), ("f7b", 6), ("f7c", 3)):
    f = A.load(exp); f["arm"] = f.trigger + "|" + f["mode"]
    r = runs_h(f, K, h); r["offset"] = (r.onset - 12) % 4 + 1
    r["unit"] = r.segment + "_" + r.seed.astype(str) + "_" + r.onset.astype(str); r.to_csv(f"{A.RES}/{exp}_runs.csv", index=False)
    print(f"\n===== {exp} runs", len(r), "units", r.unit.nunique())
    print(r.groupby("arm")[C].mean().round(3).to_string()); print(r.groupby(["segment", "arm"])[C].mean().round(3).to_string())
    print(r.pivot_table(index="arm", columns="offset", values="miss").round(2).to_string())
    print("by actual weeks since last retrain (exploratory)")
    print(r.pivot_table(index="arm", columns="since", values="miss", aggfunc=["mean", "size"]).round(2).to_string())
    for seg in ["all"] + sorted(r.segment.unique()):
        q = r if seg == "all" else r[r.segment == seg]
        cmp(q, "OURS|keep", "OURS|reset", f"{exp} {seg} keep-reset")
        cmp(q, "OURS|carry", "OURS|keep", f"{exp} {seg} carry-keep")
    if exp == "f7a":   # P17: reset at d=2 against the same units at d=0 in F6
        g = pd.read_csv(f"{A.RES}/f6_runs.csv"); g = g[(g.arm == "OURS|reset") & (g.seed < 5)].assign(arm="d0")
        q = pd.concat([r[r.arm == "OURS|reset"].assign(arm="d2"), g])
        cmp(q, "d2", "d0", "f7a P17 reset d2-d0")
    if exp == "f7c":   # static LightGBM drop per segment: recall of the never-retrained model, before vs from the onset
        s = f[f.trigger == "none"].assign(post=lambda x: x.window >= x.onset).groupby(["segment", "post"]).apply(
            lambda x: x.static_tp.sum() / x.n_fraud.sum()).unstack()
        print("static LightGBM recall before / from onset"); print(s.round(3).to_string())
