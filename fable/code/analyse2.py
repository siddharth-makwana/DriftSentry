"""Analysis of F5 exactly as fixed in protocol_2.md (written before the results existed)."""
import pandas as pd
import analyse as A
pd.set_option("display.width", 200)
f = A.load("f5a"); r = A.runs(f, ["seed", "order", "onset", "d", "trigger", "mode"])
r["j"] = r.onset - 17; r["stream"] = r.seed.astype(str) + "_" + r.order.astype(str); r.to_csv(f"{A.RES}/f5a_runs.csv", index=False)
print("F5a runs", len(r), "streams", r.stream.nunique())
print("missed B by j"); print(r.pivot_table(index="mode", columns="j", values="miss").round(2).to_string())
print(r.groupby("mode")[["miss", "recall", "new_recall", "pre_alarms", "retrains"]].mean().round(3).to_string())
print(r.pivot_table(index="mode", columns="j", values=["recall", "retrains", "pre_alarms"]).round(3).to_string())
r2 = r.assign(mode=r["mode"].replace({"carry": "keep", "keep": "reset"}))      # boot() computes keep - reset: here carry - keep
for zone, z in (("all", r2.j > 0), ("j1-2", r2.j <= 2), ("j3-5", r2.j > 2)):
    q = r2[z]
    print(f"F5a {zone:5s} carry-keep miss %+.3f [%+.3f,%+.3f] n=%d" % A.boot(q, "stream", "miss", "keep", "reset"),
          " recall %+.4f [%+.4f,%+.4f]" % A.boot(q, "stream", "recall", "keep", "reset")[:3],
          " retrains %+.3f [%+.3f,%+.3f]" % A.boot(q, "stream", "retrains", "keep", "reset")[:3])

f = pd.concat([A.load("f2"), A.load("f5b")], ignore_index=True)
f = f[(f.trigger == "OURS") & (f.floor == 4)]
r = A.runs(f, ["segment", "seed", "onset", "trigger", "floor", "mode"]); r["unit"] = r.seed.astype(str) + "_" + r.onset.astype(str)
r.to_csv(f"{A.RES}/f5b_runs.csv", index=False)
print("\nF5b"); print(r.groupby("mode")[["miss", "recall", "new_recall", "pre_alarms", "retrains"]].mean().round(3).to_string())
print(r.pivot_table(index="mode", columns="since", values="miss", aggfunc=["mean", "size"]).round(2).to_string())
r2 = r[r["mode"] != "reset"].assign(mode=lambda x: x["mode"].replace({"keep": "reset", "carry": "keep"}))
print("F5b carry-keep miss %+.3f [%+.3f,%+.3f] n=%d" % A.boot(r2, "unit", "miss", "keep", "reset"),
      " retrains %+.3f [%+.3f,%+.3f]" % A.boot(r2, "unit", "retrains", "keep", "reset")[:3])
