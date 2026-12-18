"""Analysis of F1-F3 exactly as fixed in protocol.md. Prints every number used in the paper; writes results/*.csv tables."""
import glob, os
import numpy as np, pandas as pd
from scipy import stats
import engine as E
RES = os.path.join(E.HERE, "..", "results")
RNG = np.random.default_rng(0)


def load(x):
    return pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{RES}/{x}/*.csv.gz"))], ignore_index=True)


def runs(df, keys, extra_d=True):
    def one(g):
        on = g.onset.iloc[0]; d = g.d.iloc[0] if "d" in g else 0
        al = g.window[g.alarm].values; hit = al[(al >= on) & (al <= on + 3 + d)]
        post, pre = g[g.window >= on], g[g.window < on]
        ls = pre.window[pre.retrained].max() if pre.retrained.any() else np.nan
        return pd.Series(dict(miss=float(len(hit) == 0), delay=hit[0] - on if len(hit) else np.nan, recall=post.recall.mean(),
                              missed_fraud=(post.n_fraud - post.tp).sum(), new_recall=post.tp_new.sum() / max(post.n_new.sum(), 1),
                              pre_alarms=int(pre.alarm.sum()), retrains=int(g.retrained.sum()), since=on - ls))
    return df.groupby(keys, sort=False).apply(one).reset_index()


def boot(r, unit, col, a, b, n=10000):
    """mean(a) - mean(b) with a percentile CI, resampling whole units."""
    pa, pb = r[r["mode"] == a].groupby(unit)[col].mean(), r[r["mode"] == b].groupby(unit)[col].mean()
    x = (pa - pb).values
    m = x[RNG.integers(len(x), size=(n, len(x)))].mean(1)
    return x.mean(), *np.percentile(m, [2.5, 97.5]), len(x)


if __name__ == "__main__":
    pd.set_option("display.width", 200); pd.set_option("display.max_columns", 40)
    f = load("f1"); r = runs(f, ["seed", "family", "onset", "d", "trigger", "mode"])
    r["offset"] = r.onset - 20; r["stream"] = r.seed.astype(str) + r.family; r.to_csv(f"{RES}/f1_runs.csv", index=False)
    print("F1 runs", len(r), "streams", r.stream.nunique())
    print("\nF1 miss rate by offset"); print(r.pivot_table(index=["d", "trigger", "mode"], columns="offset", values="miss").round(2).to_string())
    print("\nF1 recall by offset"); print(r.pivot_table(index=["d", "trigger", "mode"], columns="offset", values="recall").round(3).to_string())
    print("\nF1 overall"); print(r.groupby(["d", "trigger", "mode"])[["miss", "recall", "missed_fraud", "pre_alarms", "retrains"]].mean().round(3).to_string())
    for d in (0, 2):
        for t in r.trigger.unique():
            for zone, z in (("all", r.offset == r.offset), ("zone", (r.offset >= 1 - d) & (r.offset <= 2)), ("outside", (r.offset < 1 - d) | (r.offset > 2))):
                q = r[(r.d == d) & (r.trigger == t) & z]
                print(f"F1 d={d} {t:13s} {zone:8s} keep-reset miss %+.3f [%+.3f,%+.3f] n=%d" % boot(q, "stream", "miss", "keep", "reset"),
                      " recall %+.4f [%+.4f,%+.4f]" % boot(q, "stream", "recall", "keep", "reset")[:3])
    print("\nF1 OURS miss by family"); print(r[r.trigger == "OURS"].pivot_table(index=["d", "family", "mode"], columns="offset", values="miss").round(2).to_string())

    f = load("f2"); f["arm"] = f.trigger + "|" + f.floor.astype(str) + "|" + f["mode"]
    r = runs(f, ["segment", "seed", "onset", "arm", "trigger", "floor", "mode"]); r["offset"] = (r.onset - 12) % 4 + 1
    r["unit"] = r.seed.astype(str) + "_" + r.onset.astype(str); r.to_csv(f"{RES}/f2_runs.csv", index=False)
    print("\nF2 overall", len(r)); print(r.groupby(["segment", "arm"])[["miss", "delay", "recall", "new_recall", "missed_fraud", "pre_alarms", "retrains"]].mean().round(3).to_string())
    print(r.pivot_table(index="arm", columns="offset", values="miss").round(2).to_string())
    print("by actual windows since last retrain (exploratory)"); print(r.pivot_table(index="arm", columns="since", values="miss", aggfunc=["mean", "size"]).round(2).to_string())
    for t in ("OURS", "HDDM_A-fraud"):
        for zone, z in (("all", r.offset > 0), ("offsets1-2", r.offset <= 2), ("offsets3-4", r.offset > 2)):
            q = r[(r.trigger == t) & (r.floor == 4) & z]
            print(f"F2 {t:13s} {zone:10s} keep-reset miss %+.3f [%+.3f,%+.3f] n=%d" % boot(q, "unit", "miss", "keep", "reset"),
                  " recall %+.4f [%+.4f,%+.4f]" % boot(q, "unit", "recall", "keep", "reset")[:3])
            print("     by seed only", "%+.3f [%+.3f,%+.3f] n=%d" % boot(q, "seed", "miss", "keep", "reset"))

    f = load("f3")
    r = f.groupby(["family", "seed", "d", "arm"]).agg(auc=("auc_pr", "mean"), st=("static_auc_pr", "mean"), retr=("retrained", "sum"),
                                                      alarms=("alarm", "sum"), recall=("recall", "mean")).reset_index()
    r["gain"] = r.auc - r.st; r.to_csv(f"{RES}/f3_runs.csv", index=False)
    print("\nF3", len(r)); print(r.groupby(["family", "d", "arm"])[["gain", "retr", "alarms", "recall"]].mean().round(4).to_string())
    for fam in ("rf", "lgbm", "xgb"):
        for d in (0, 2, 4):
            p = r[(r.family == fam) & (r.d == d)].pivot(index="seed", columns="arm", values="gain")
            for a, b in (("RECIPE-CAL", "Periodic-4"), ("RECIPE-CAL", "RECIPE"), ("RECIPE", "Periodic-4")):
                x = (p[a] - p[b]).values; h = stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
                print(f"F3 {fam:4s} d={d} {a:10s} - {b:10s} {x.mean():+.4f} [{x.mean()-h:+.4f},{x.mean()+h:+.4f}] {(x>0).sum()}/{len(x)}")
