"""protocol_4 grids. python code/grid3.py f7a|f7b|f7c [--procs 5]. Resumable per stream."""
import argparse, os
from multiprocessing import Pool
import pandas as pd
import engine as E, engine2 as E2, engine3 as E3
from grid2 import SEG6
RES = os.path.join(E.HERE, "..", "results")
ARMS = (("OURS", "reset"), ("OURS", "keep"), ("OURS", "carry"), (None, "keep"))


def job(exp, seed, seg):
    ds = {"f7a": lambda: E2.IEEE2(seed, *SEG6[seg]), "f7b": lambda: E3.IEEE3(seed, *SEG6[seg]),
          "f7c": lambda: E2.IEEE2(seed, *SEG6[seg], family="lgbm")}[exp]()
    d, last = (2, 6) if exp == "f7a" else (0, 6) if exp == "f7b" else (0, 4)
    out = []
    for on in range(12, 20):
        for trig, mode in ARMS:
            out.append(E.run(ds, trig, 4, mode, "calendar", d, on, on + last).assign(
                seed=seed, segment=seg, onset=on, d=d, trigger=trig or "none", floor=4, mode=mode))
        ds.cp = {}
    return pd.concat(out)


def work(x):
    exp, seed, seg = x
    path = f"{RES}/{exp}/{seed}_{seg}.csv.gz"
    if not os.path.exists(path):
        df = job(exp, seed, seg); df.to_csv(path + ".tmp", index=False, compression="gzip"); os.replace(path + ".tmp", path)
    return x


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("exp"); ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    jobs = [(a.exp, s, g) for s in range(5) for g in SEG6]
    os.makedirs(f"{RES}/{a.exp}", exist_ok=True)
    print(a.exp, len(jobs), "streams", flush=True)
    with Pool(a.procs) as p:
        for j in p.imap_unordered(work, jobs):
            print("done", j, flush=True)
