"""F1, F2, F3 grids. Resumable per stream: python code/grid.py f1|f2|f3 [--procs 5]"""
import argparse, os
from multiprocessing import Pool
import numpy as np, pandas as pd
import engine as E
RES = os.path.join(E.HERE, "..", "results")
SEG = {"C": (2,), "W": (0,), "HRS": (1, 3, 4)}
FAMS = ("small_transfer_ring", "fake_merchant_billing")


def pattern(seed, fam):
    import drift_injection as DI
    r = np.random.default_rng(50_000 + seed)
    while True:
        p = DI.draw_pattern(r)
        if p["family"] == fam:
            return p


def f1(a):
    seed, fam = a
    ds, out = E.PaySim(seed, pattern(seed, fam), 100), []
    for on in range(18, 27):
        for d in (0, 2):
            for trig in ("OURS", "HDDM_A-fraud", "DDM-fraud", "ADWIN-fraud"):
                for mode in ("reset", "keep"):
                    out.append(E.run(ds, trig, 7, mode, "calendar", d, on, on + 4).assign(
                        seed=seed, family=fam, onset=on, d=d, trigger=trig, mode=mode))
        for k in [k for k in ds.cm if any(x[1] == on for x in k)]:
            del ds.cm[k]                                     # models that saw this onset are not reused
        ds.cp, ds.cw = {}, {k: v for k, v in ds.cw.items() if k[1] is None}
    return pd.concat(out)


def f2(a):
    seed, seg = a
    ds, out = E.IEEE(seed, SEG[seg]), []
    for on in range(12, 20):
        for trig, floor, mode in (("OURS", 4, "reset"), ("OURS", 4, "keep"), ("HDDM_A-fraud", 4, "reset"),
                                  ("HDDM_A-fraud", 4, "keep"), ("OURS", None, "reset"), (None, 4, "keep")):
            out.append(E.run(ds, trig, floor, mode, "calendar", 0, on, on + 4).assign(
                seed=seed, segment=seg, onset=on, trigger=trig or "none", floor=floor or 0, mode=mode))
        ds.cp = {}
    return pd.concat(out)


def f3(a):
    seed, fam = a
    ds, out = E.IEEE(seed, None, fam), []
    for d in (0, 2, 4):
        for arm, trig, clock in (("Periodic-4", None, "calendar"), ("RECIPE", "OURS", "label"), ("RECIPE-CAL", "OURS", "calendar")):
            out.append(E.run(ds, trig, 4, "keep", clock, d, None, recal=True).assign(seed=seed, family=fam, d=d, arm=arm))
    return pd.concat(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("exp"); ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    if a.exp == "f1":
        fn, jobs = f1, [(s, f) for s in range(10) for f in FAMS]
    elif a.exp == "f2":
        g = pd.read_csv(f"{RES}/f2_gate.csv").groupby(["segment", "state"]).recall.mean().unstack()
        fn, jobs = f2, [(s, k) for k in SEG if g.absent[k] - g.present[k] >= 0.15 for s in range(5)]
    else:
        fn, jobs = f3, [(s, f) for f in ("rf", "lgbm", "xgb") for s in range(10, 20)]
    os.makedirs(f"{RES}/{a.exp}", exist_ok=True)
    path = lambda j: f"{RES}/{a.exp}/{j[0]}_{j[1]}.csv.gz"
    jobs = [j for j in jobs if not os.path.exists(path(j))]
    print(a.exp, len(jobs), "streams", flush=True)
    with Pool(a.procs, maxtasksperchild=None) as pool:
        res = [(j, pool.apply_async(fn, (j,))) for j in jobs]
        for j, r in res:
            r.get().to_csv(path(j), index=False); print("done", j, flush=True)
