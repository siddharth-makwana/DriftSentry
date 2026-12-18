"""protocol_2 grids. python code/grid2.py f5a|f5b [--procs 5]. Resumable per stream."""
import argparse, os
from multiprocessing import Pool
import pandas as pd
import engine as E, engine2 as E2
from grid import pattern, FAMS, SEG
RES = os.path.join(E.HERE, "..", "results")


def f5a(a):
    seed, order = a
    fa, fb = (FAMS[0], FAMS[1]) if order == 0 else (FAMS[1], FAMS[0])
    ds, out = E2.PaySim2(seed, pattern(seed, fa), pattern(seed, fb), 100), []
    for on2 in range(18, 23):
        for mode in ("keep", "carry"):
            out.append(E.run(ds, "OURS", 7, mode, "calendar", 0, (17, on2), on2 + 4).assign(
                seed=seed, order=order, onset=on2, d=0, trigger="OURS", mode=mode))
        ds.cm, ds.cp = {}, {}
        ds.cw = {k: v for k, v in ds.cw.items() if k[1] == (None, None)}
    return pd.concat(out)


def f5b(a):
    seed, seg = a
    ds, out = E.IEEE(seed, SEG[seg]), []
    for on in range(12, 20):
        out.append(E.run(ds, "OURS", 4, "carry", "calendar", 0, on, on + 4).assign(
            seed=seed, segment=seg, onset=on, trigger="OURS", floor=4, mode="carry"))
        ds.cp = {}
    return pd.concat(out)


SEG6 = {"credit": ("card6", 0), "debit": ("card6", 1), "visa": ("card4", 2)}   # the segments that passed results/f6_gate.csv


def f6(a):
    seed, seg = a
    ds, out = E2.IEEE2(seed, *SEG6[seg]), []
    for on in range(12, 20):
        for trig, floor, mode in (("OURS", 4, "reset"), ("OURS", 4, "keep"), ("OURS", 4, "carry"), ("HDDM_A-fraud", 4, "reset"),
                                  ("HDDM_A-fraud", 4, "keep"), (None, 4, "keep")):
            out.append(E.run(ds, trig, floor, mode, "calendar", 0, on, on + 4).assign(
                seed=seed, segment=seg, onset=on, trigger=trig or "none", floor=floor, mode=mode))
        ds.cp = {}
    return pd.concat(out)


def work(x):
    fn, exp, job = x
    path = f"{RES}/{exp}/{job[0]}_{job[1]}.csv.gz"
    if not os.path.exists(path):
        df = globals()[fn](job); df.to_csv(path + ".tmp", index=False, compression="gzip"); os.replace(path + ".tmp", path)
    return job


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("exp"); ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    jobs = {"f5a": [(s, o) for s in range(10) for o in (0, 1)], "f5b": [(s, "W") for s in range(5)],
            "f6": [(s, g) for s in range(10) for g in SEG6]}[a.exp]
    os.makedirs(f"{RES}/{a.exp}", exist_ok=True)
    print(a.exp, len(jobs), "streams", flush=True)
    with Pool(a.procs) as p:
        for j in p.imap_unordered(work, [(a.exp, a.exp, j) for j in jobs]):
            print("done", j, flush=True)
