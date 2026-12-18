"""Engine must reproduce the published H9 runs exactly."""
import sys, time
import numpy as np, pandas as pd
import engine as E
H = E.ROOT + "/experiments/H9_recipe/results/"
import drift_injection as DI
o = pd.read_csv(H + "h9_paysim_windows.csv.gz"); t = time.time()
ds = E.PaySim(5, DI.draw_pattern(np.random.default_rng(10_005)), 200, 8)
for arm, mode in (("RECIPE", "keep"), ("-keep", "reset")):
    a = o[(o.arm == arm) & (o.seed == 5) & (o.magnitude == 200)]
    b = E.run(ds, "OURS", 7, mode, "calendar", 0, 21)
    print("paysim", arm, "max|dAUC|", np.nanmax(np.abs(a.auc_pr.values - b.auc_pr.values)), "tp equal", (a.tp.values == b.tp.values).all(),
          "alarms equal", (a.alarm.values == b.alarm.values).all(), f"{time.time()-t:.0f}s", flush=True)
o = pd.read_csv(H + "h9_ieee_windows.csv.gz")
ds = E.IEEE(0, None, "rf", 8)
for d in (0, 2):
    for arm, trig, mode, clock in (("RECIPE", "OURS", "keep", "label"), ("-keep", "OURS", "reset", "label"), ("Periodic-4", None, "keep", "calendar")):
        a = o[(o.arm == arm) & (o.seed == 0) & (o.label_delay == d)]
        b = E.run(ds, trig, 4, mode, clock, d, None, recal=True)
        print("ieee", arm, d, "max|dAUC|", np.nanmax(np.abs(a.auc_pr.values - b.auc_pr.values)), "tp equal", (a.tp.values == b.tp.values).all(),
              "retrains", a.retrained.sum(), b.retrained.sum(), f"{time.time()-t:.0f}s", flush=True)
