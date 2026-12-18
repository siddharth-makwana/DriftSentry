"""Analysis of F6 exactly as fixed in protocol_3.md (written before the results existed)."""
import pandas as pd
import analyse as A
pd.set_option("display.width", 220)
f = A.load("f6"); f["arm"] = f.trigger + "|" + f["mode"]
r = A.runs(f, ["segment", "seed", "onset", "arm", "trigger", "mode"]); r["offset"] = (r.onset - 12) % 4 + 1
r["unit"] = r.segment + "_" + r.seed.astype(str) + "_" + r.onset.astype(str); r.to_csv(f"{A.RES}/f6_runs.csv", index=False)
print("F6 runs", len(r), "units", r.unit.nunique())
C = ["miss", "delay", "recall", "new_recall", "missed_fraud", "pre_alarms", "retrains"]
print(r.groupby("arm")[C].mean().round(3).to_string()); print(r.groupby(["segment", "arm"])[C].mean().round(3).to_string())
print(r.pivot_table(index="arm", columns="offset", values="miss").round(2).to_string())
print(r.pivot_table(index="arm", columns="offset", values="recall").round(3).to_string())
print("by actual weeks since last retrain (exploratory)"); print(r.pivot_table(index="arm", columns="since", values="miss", aggfunc=["mean", "size"]).round(2).to_string())
def cmp(q, a, b, tag):
    q = q[q.arm.isin([a, b])].assign(mode=lambda x: x.arm.map({a: "keep", b: "reset"}))
    print(f"F6 {tag:22s} miss %+.3f [%+.3f,%+.3f] n=%d" % A.boot(q, "unit", "miss", "keep", "reset"),
          " recall %+.4f [%+.4f,%+.4f]" % A.boot(q, "unit", "recall", "keep", "reset")[:3],
          " new_recall %+.4f [%+.4f,%+.4f]" % A.boot(q, "unit", "new_recall", "keep", "reset")[:3],
          " retrains %+.3f [%+.3f,%+.3f]" % A.boot(q, "unit", "retrains", "keep", "reset")[:3])
for seg in ["all"] + sorted(r.segment.unique()):
    q = r if seg == "all" else r[r.segment == seg]
    cmp(q, "OURS|keep", "OURS|reset", f"{seg} keep-reset")
    cmp(q, "OURS|carry", "OURS|keep", f"{seg} carry-keep")
    cmp(q, "HDDM_A-fraud|keep", "HDDM_A-fraud|reset", f"{seg} HDDM keep-reset")
for z, zz in (("offsets1-2", r.offset <= 2), ("offsets3-4", r.offset > 2)):
    cmp(r[zz], "OURS|keep", "OURS|reset", f"{z} keep-reset")
